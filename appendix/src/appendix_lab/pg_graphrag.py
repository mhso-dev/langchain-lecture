"""A-13 PostgreSQL(pgvector + WITH RECURSIVE) 보조 호환 모듈.

라이브 PostgreSQL(127.0.0.1:15432)의 WITH RECURSIVE 다중 홉 경로 결과와
내장 SQLite3 재귀 CTE 결과를 교차 비교하기 위한 경량 참조 구현을 제공합니다.
"""

from __future__ import annotations

import json
import sqlite3
from typing import Any

import numpy as np


class SQLiteRecursiveGraphStore:
    """WITH RECURSIVE 재귀 경로 교차 검증용 내장 SQLite3 참조 저장소."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self.conn = sqlite3.connect(db_path)
        self.conn.execute("PRAGMA foreign_keys = ON")

    def init_schema(self, reset: bool = True) -> None:
        if reset:
            self.conn.execute("DROP TABLE IF EXISTS graph_edges")
            self.conn.execute("DROP TABLE IF EXISTS graph_nodes")
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS graph_nodes ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, node_type TEXT NOT NULL, "
            "name TEXT UNIQUE NOT NULL, summary TEXT NOT NULL, embedding_json TEXT NOT NULL)"
        )
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS graph_edges ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "src_id INTEGER NOT NULL REFERENCES graph_nodes(id) ON DELETE CASCADE, "
            "rel_type TEXT NOT NULL, "
            "dst_id INTEGER NOT NULL REFERENCES graph_nodes(id) ON DELETE CASCADE, "
            "source_doc TEXT NOT NULL, UNIQUE (src_id, rel_type, dst_id))"
        )
        self.conn.commit()

    def upsert_nodes(self, nodes: list[dict[str, str]], vecs: list[list[float]]) -> None:
        sql = (
            "INSERT INTO graph_nodes (node_type, name, summary, embedding_json) "
            "VALUES (?, ?, ?, ?) ON CONFLICT (name) DO UPDATE SET "
            "node_type = excluded.node_type, summary = excluded.summary, "
            "embedding_json = excluded.embedding_json"
        )
        for node, vec in zip(nodes, vecs):
            self.conn.execute(
                sql,
                (node["node_type"], node["name"], node["summary"], json.dumps(vec)),
            )
        self.conn.commit()

    def upsert_edges(self, edges: list[tuple[str, str, str, str]]) -> None:
        sql = (
            "INSERT INTO graph_edges (src_id, rel_type, dst_id, source_doc) "
            "SELECT s.id, ?, d.id, ? FROM graph_nodes s "
            "JOIN graph_nodes d ON d.name = ? WHERE s.name = ? "
            "ON CONFLICT (src_id, rel_type, dst_id) DO UPDATE SET "
            "source_doc = excluded.source_doc"
        )
        for src, rel, dst, doc in edges:
            self.conn.execute(sql, (rel, doc, dst, src))
        self.conn.commit()

    def recursive_multihop(
        self,
        seed_names: list[str],
        max_hops: int = 3,
        rel_types: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        if not seed_names:
            return []
        seed_ph = ",".join(["?"] * len(seed_names))
        rel_clause, params = "", [*seed_names, max_hops]
        if rel_types:
            rel_clause = f"AND e.rel_type IN ({','.join(['?'] * len(rel_types))})"
            params.extend(rel_types)
        sql = f"""
            WITH RECURSIVE traverse AS (
                SELECT n.id AS curr_id, n.name AS curr_name, n.node_type AS curr_type,
                       0 AS depth, ',' || n.id || ',' AS visited_ids,
                       n.name AS path_names, '' AS path_rels, '' AS source_docs
                FROM graph_nodes n WHERE n.name IN ({seed_ph})
                UNION ALL
                SELECT dst.id, dst.name, dst.node_type, t.depth + 1,
                       t.visited_ids || dst.id || ',',
                       t.path_names || ' -> ' || dst.name,
                       CASE WHEN t.path_rels = '' THEN e.rel_type
                            ELSE t.path_rels || ',' || e.rel_type END,
                       CASE WHEN t.source_docs = '' THEN e.source_doc
                            ELSE t.source_docs || ',' || e.source_doc END
                FROM traverse t
                JOIN graph_edges e ON e.src_id = t.curr_id
                JOIN graph_nodes dst ON dst.id = e.dst_id
                WHERE t.depth < ?
                  AND instr(t.visited_ids, ',' || dst.id || ',') = 0 {rel_clause}
            )
            SELECT curr_name, curr_type, depth, path_names, path_rels, source_docs
            FROM traverse WHERE depth >= 1 ORDER BY depth, path_names;
        """
        rows = self.conn.execute(sql, params).fetchall()
        return [
            {
                "target": r[0],
                "target_type": r[1],
                "depth": int(r[2]),
                "path_nodes": r[3].split(" -> "),
                "path": r[3],
                "relations": r[4].split(",") if r[4] else [],
                "source_docs": r[5].split(",") if r[5] else [],
            }
            for r in rows
        ]

    def vector_seed_search(
        self, query_vec: list[float], top_k: int = 2
    ) -> list[dict[str, Any]]:
        q = np.array(query_vec, dtype=np.float32)
        q_norm = float(np.linalg.norm(q)) + 1e-12
        rows = self.conn.execute(
            "SELECT name, node_type, summary, embedding_json FROM graph_nodes"
        ).fetchall()
        scored = []
        for name, node_type, summary, emb_json in rows:
            v = np.array(json.loads(emb_json), dtype=np.float32)
            sim = float(np.dot(q, v) / (q_norm * (float(np.linalg.norm(v)) + 1e-12)))
            scored.append(
                {
                    "name": name,
                    "node_type": node_type,
                    "summary": summary,
                    "similarity": round(sim, 4),
                }
            )
        scored.sort(key=lambda x: x["similarity"], reverse=True)
        return scored[:top_k]
