"""LangChain v1.5 표준 langchain_core.indexing.RecordManager 기반 영속 SQLiteRecordManager."""

from __future__ import annotations

import sqlite3
import time
from typing import Sequence

from langchain_core.indexing import RecordManager


class SQLiteRecordManager(RecordManager):
    """문서 청크 해시(key), 출처(group_id), 갱신 시각을 SQLite에 영속 기록하는 RecordManager."""

    def __init__(self, namespace: str, db_path: str) -> None:
        super().__init__(namespace=namespace)
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)

    def create_schema(self) -> None:
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS upsertion_record ("
            "ns TEXT, key TEXT, group_id TEXT, updated_at REAL, PRIMARY KEY (ns, key))"
        )
        self.conn.commit()

    async def acreate_schema(self) -> None:
        self.create_schema()

    def get_time(self) -> float:
        return time.time()

    async def aget_time(self) -> float:
        return self.get_time()

    def update(
        self,
        keys: Sequence[str],
        group_ids: Sequence[str | None] | None = None,
        time_at_least: float | None = None,
    ) -> None:
        now = max(self.get_time(), time_at_least or 0.0)
        gids = group_ids or [None] * len(keys)
        self.conn.executemany(
            "INSERT OR REPLACE INTO upsertion_record (ns, key, group_id, updated_at) VALUES (?, ?, ?, ?)",
            [(self.namespace, k, g, now) for k, g in zip(keys, gids)],
        )
        self.conn.commit()

    async def aupdate(
        self,
        keys: Sequence[str],
        group_ids: Sequence[str | None] | None = None,
        time_at_least: float | None = None,
    ) -> None:
        self.update(keys, group_ids=group_ids, time_at_least=time_at_least)

    def exists(self, keys: Sequence[str]) -> list[bool]:
        cur = self.conn.cursor()
        return [
            cur.execute(
                "SELECT 1 FROM upsertion_record WHERE ns=? AND key=?",
                (self.namespace, k),
            ).fetchone()
            is not None
            for k in keys
        ]

    async def aexists(self, keys: Sequence[str]) -> list[bool]:
        return self.exists(keys)

    def list_keys(
        self,
        *,
        before: float | None = None,
        after: float | None = None,
        group_ids: Sequence[str | None] | None = None,
        limit: int | None = None,
    ) -> list[str]:
        q, params = "SELECT key FROM upsertion_record WHERE ns=?", [self.namespace]
        if before is not None:
            q += " AND updated_at < ?"
            params.append(before)
        if after is not None:
            q += " AND updated_at > ?"
            params.append(after)
        if group_ids is not None:
            placeholders = ",".join("?" for _ in group_ids)
            q += f" AND group_id IN ({placeholders})"
            params.extend(group_ids)
        if limit is not None:
            q += f" LIMIT {int(limit)}"
        return [r[0] for r in self.conn.execute(q, params).fetchall()]

    async def alist_keys(
        self,
        *,
        before: float | None = None,
        after: float | None = None,
        group_ids: Sequence[str | None] | None = None,
        limit: int | None = None,
    ) -> list[str]:
        return self.list_keys(before=before, after=after, group_ids=group_ids, limit=limit)

    def delete_keys(self, keys: Sequence[str]) -> None:
        self.conn.executemany(
            "DELETE FROM upsertion_record WHERE ns=? AND key=?",
            [(self.namespace, k) for k in keys],
        )
        self.conn.commit()

    async def adelete_keys(self, keys: Sequence[str]) -> None:
        self.delete_keys(keys)
