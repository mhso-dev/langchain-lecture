"""편성 변경 승인 API — ① 데이터 계층 (Unit 10 미션 제공 파일 · Unit 09 완성본을 컨테이너용으로 옮긴 것)

PostgreSQL에 편성표와 변경 요청을 올리고, 심사(SQL) · 반영(트랜잭션) · 규정 검색(pgvector)을 만듭니다.
이 파일은 고치지 않습니다. Unit 10에서 만드는 것은 이 앱을 담는 그릇(이미지·Compose·백업·검사)입니다.

    S1  스키마 만들기 · CSV 적재            init_schema · seed
    S2  변경 요청 심사 (SQL)                judge_change_request
    S3  반영과 반려 (트랜잭션)              apply_change · reject_change
    S4  규정 검색 (pgvector)                index_policy · search_policy

접속 정보는 환경변수 DATABASE_URL 하나로 받습니다(코드에 주소·비밀번호를 적지 않습니다).
테이블은 스키마 APP_SCHEMA(기본 sched)에 만듭니다.
"""

from __future__ import annotations

import csv
import json
import os
import re
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row


from schedule_model import EMBED_DIM, embed_texts

DATA_DIR = Path(os.environ.get("APP_SEED_DIR", Path(__file__).resolve().parent / "seed"))
DEFAULT_SCHEMA = os.environ.get("APP_SCHEMA", "sched")


def get_postgres_uri() -> str:
    """DATABASE_URL이 없으면 바로 멈춥니다. 기본값으로 엉뚱한 DB에 붙는 것보다 켜지지 않는 편이 안전합니다."""
    uri = os.environ.get("DATABASE_URL")
    if not uri:
        raise RuntimeError("환경변수 DATABASE_URL이 없습니다. .env 파일과 compose.yaml의 environment를 확인하세요.")
    return uri


# ---------------------------------------------------------------------------
# 접속 (제공)
# ---------------------------------------------------------------------------
def check_schema_name(schema: str) -> str:
    """스키마 이름은 SQL 문자열에 직접 들어가므로 안전한 글자만 허용합니다."""
    if not re.match(r"^[a-z_][a-z0-9_]{1,48}$", schema):
        raise ValueError(f"안전하지 않은 스키마 이름입니다: {schema!r}")
    return schema


def scoped_uri(schema: str = DEFAULT_SCHEMA) -> str:
    """이 접속에서 만드는 테이블(체크포인트 포함)이 지정 스키마에만 생기도록 search_path를 붙인 URI."""
    base = get_postgres_uri()
    sep = "&" if "?" in base else "?"
    return f"{base}{sep}options={urllib.parse.quote(f'-c search_path={check_schema_name(schema)},public')}"


def connect(schema: str = DEFAULT_SCHEMA) -> psycopg.Connection:
    """dict로 행을 돌려주는 접속. with 블록을 벗어나면 커밋(예외면 롤백)하고 닫힙니다."""
    return psycopg.connect(scoped_uri(schema), row_factory=dict_row)


# ---------------------------------------------------------------------------
# S1. 스키마 만들기 · CSV 적재
# ---------------------------------------------------------------------------
DDL = """
CREATE TABLE users (
    user_id  text PRIMARY KEY,
    name     text NOT NULL,
    team_id  text NOT NULL,
    role     text NOT NULL
);
CREATE TABLE slots (
    slot_id  text PRIMARY KEY,
    start_at timestamp NOT NULL,
    end_at   timestamp NOT NULL,
    channel  text NOT NULL,
    program  text NOT NULL,
    team_id  text NOT NULL,
    status   text NOT NULL CHECK (status IN ('confirmed', 'tentative', 'blocked', 'cancelled')),
    studio   text NOT NULL,
    CHECK (end_at > start_at)
);
CREATE TABLE change_requests (
    cr_id        text PRIMARY KEY,
    slot_id      text NOT NULL REFERENCES slots(slot_id),
    requested_by text NOT NULL REFERENCES users(user_id),
    kind         text NOT NULL CHECK (kind IN ('move', 'swap', 'cancel')),
    new_start    timestamp,
    new_end      timestamp,
    swap_with    text REFERENCES slots(slot_id),
    reason       text NOT NULL,
    status       text NOT NULL CHECK (status IN ('pending', 'approved', 'rejected')),
    requested_at timestamp NOT NULL,
    decided_by   text,
    decided_at   timestamptz
);
CREATE TABLE audit_log (
    id     bigserial PRIMARY KEY,
    cr_id  text NOT NULL REFERENCES change_requests(cr_id),
    action text NOT NULL CHECK (action IN ('APPLIED', 'REJECTED')),
    actor  text NOT NULL,
    detail jsonb NOT NULL,
    at     timestamptz NOT NULL DEFAULT now()
);
-- 제6조: 승인·반려 결정은 한 요청에 한 번만 기록됩니다. 코드가 틀려도 DB가 두 번째 기록을 막습니다.
CREATE UNIQUE INDEX audit_one_decision_per_cr ON audit_log (cr_id);
CREATE TABLE policy_chunks (
    id        serial PRIMARY KEY,
    article   text NOT NULL,
    title     text NOT NULL,
    body      text NOT NULL,
    embedding vector(%(dim)s) NOT NULL
);
CREATE TABLE review_threads (
    thread_id  text PRIMARY KEY,
    owner_id   text NOT NULL REFERENCES users(user_id),
    cr_id      text NOT NULL REFERENCES change_requests(cr_id),
    created_at timestamptz NOT NULL DEFAULT now()
);
"""


def init_schema(schema: str = DEFAULT_SCHEMA, reset: bool = True) -> None:
    """전용 스키마를 (다시) 만들고 테이블을 올립니다. reset=True면 이 스키마의 기존 내용은 지웁니다."""
    check_schema_name(schema)
    with psycopg.connect(get_postgres_uri(), autocommit=True) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        if reset:
            conn.execute(f"DROP SCHEMA IF EXISTS {schema} CASCADE")
        conn.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    with connect(schema) as conn:
        if conn.execute("SELECT to_regclass('slots') AS t").fetchone()["t"] is None:
            conn.execute(DDL.replace("%(dim)s", str(EMBED_DIM)))


def _read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _ts(date: str, hhmm: str) -> datetime | None:
    return datetime.fromisoformat(f"{date}T{hhmm}:00") if date and hhmm else None


def seed(conn: psycopg.Connection, data_dir: Path = DATA_DIR) -> dict:
    """CSV 3개를 테이블에 올립니다. 날짜·시각 문자열은 timestamp로 바꿔 넣습니다(문자열 비교로는 겹침을 못 잽니다)."""
    for row in _read_csv(data_dir / "members.csv"):
        conn.execute("INSERT INTO users VALUES (%s, %s, %s, %s)", [row["user_id"], row["name"], row["team_id"], row["role"]])
    for row in _read_csv(data_dir / "schedule" / "broadcast_schedule.csv"):
        conn.execute(
            "INSERT INTO slots VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            [row["slot_id"], _ts(row["date"], row["start"]), _ts(row["date"], row["end"]), row["channel"],
             row["program"], row["team_id"], row["status"], row["studio"]])
    for row in _read_csv(data_dir / "schedule" / "change_requests.csv"):
        conn.execute(
            "INSERT INTO change_requests (cr_id, slot_id, requested_by, kind, new_start, new_end, swap_with, reason, status, requested_at)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [row["cr_id"], row["slot_id"], row["requested_by"], row["kind"], _ts(row["new_date"], row["new_start"]),
             _ts(row["new_date"], row["new_end"]), row["swap_with"] or None, row["reason"], row["status"],
             datetime.fromisoformat(row["requested_at"])])
    return table_counts(conn)


def table_counts(conn: psycopg.Connection) -> dict:
    return {t: conn.execute(f"SELECT count(*) AS n FROM {t}").fetchone()["n"]
            for t in ("users", "slots", "change_requests", "audit_log", "policy_chunks", "review_threads")}


def reset_database(schema: str = DEFAULT_SCHEMA) -> dict:
    """스키마를 처음 상태로 되돌립니다: 다시 만들기 → 적재 → 규정 색인."""
    init_schema(schema, reset=True)
    with connect(schema) as conn:
        seed(conn)
        index_policy(conn)
        return table_counts(conn)


def reset_data(schema: str = DEFAULT_SCHEMA) -> dict:
    """스키마는 그대로 두고 내용만 처음 상태로 되돌립니다(서버가 켜져 있을 때 씁니다). 체크포인트도 함께 비웁니다."""
    with connect(schema) as conn:
        conn.execute("TRUNCATE users, slots, change_requests, audit_log, policy_chunks, review_threads RESTART IDENTITY CASCADE")
        for table in ("checkpoints", "checkpoint_blobs", "checkpoint_writes"):
            if conn.execute("SELECT to_regclass(%s) AS t", [table]).fetchone()["t"] is not None:
                conn.execute(f"TRUNCATE {table}")
        seed(conn)
        index_policy(conn)
        return table_counts(conn)


def ensure_ready(schema: str = DEFAULT_SCHEMA) -> dict:
    """서버가 켜질 때 부릅니다. 테이블이 없으면 만들고, 비어 있으면 적재합니다. 이미 있는 내용은 건드리지 않습니다."""
    init_schema(schema, reset=False)
    with connect(schema) as conn:
        if conn.execute("SELECT count(*) AS n FROM slots").fetchone()["n"] == 0:
            seed(conn)
            index_policy(conn)
        return table_counts(conn)


# ---------------------------------------------------------------------------
# S2. 변경 요청 심사 (SQL)
# ---------------------------------------------------------------------------
NEIGHBOR_SQL = """
SELECT o.slot_id, o.status, o.team_id,
       (%(new_start)s < o.end_at AND o.start_at < %(new_end)s) AS overlaps,
       CASE WHEN o.start_at >= %(new_end)s
            THEN extract(epoch FROM o.start_at - %(new_end)s) / 60
            ELSE extract(epoch FROM %(new_start)s - o.end_at) / 60 END AS gap_min
FROM slots o
WHERE o.channel = %(channel)s
  AND o.start_at::date = %(new_start)s::date
  AND o.status <> 'cancelled'
  AND o.slot_id <> ALL(%(moving)s)
ORDER BY o.start_at
"""


def planned_moves(conn: psycopg.Connection, cr: dict) -> dict[str, tuple[datetime, datetime]]:
    """이 요청이 반영되면 어느 편성이 어디로 가는지: {slot_id: (새 시작, 새 끝)}. 취소는 옮기는 편성이 없습니다."""
    if cr["kind"] == "move":
        return {cr["slot_id"]: (cr["new_start"], cr["new_end"])}
    if cr["kind"] == "swap":
        a = conn.execute("SELECT start_at, end_at FROM slots WHERE slot_id = %s", [cr["slot_id"]]).fetchone()
        b = conn.execute("SELECT start_at, end_at FROM slots WHERE slot_id = %s", [cr["swap_with"]]).fetchone()
        return {cr["slot_id"]: (b["start_at"], b["end_at"]), cr["swap_with"]: (a["start_at"], a["end_at"])}
    return {}


def judge_change_request(conn: psycopg.Connection, cr_id: str) -> dict:
    """규정(BS-POL v1)대로 심사합니다. 표를 바꾸지 않습니다.

    순서: ① 거절 사유(겹침 OVERLAP · 점검 BLOCKED · 전환 간격 GAP) → ② 승인 필요(SWAP · UNDER_24H) → ③ 바로 확정
    """
    cr = conn.execute("SELECT * FROM change_requests WHERE cr_id = %s", [cr_id]).fetchone()
    if cr is None:
        return {"cr_id": cr_id, "verdict": "unknown", "reasons": ["UNKNOWN_CR"], "status": None}
    target = conn.execute("SELECT * FROM slots WHERE slot_id = %s", [cr["slot_id"]]).fetchone()
    moves = planned_moves(conn, cr)
    reasons: list[str] = []
    for moved_id, (new_start, new_end) in moves.items():
        moved = conn.execute("SELECT channel, team_id FROM slots WHERE slot_id = %s", [moved_id]).fetchone()
        neighbors = conn.execute(NEIGHBOR_SQL, {"new_start": new_start, "new_end": new_end, "channel": moved["channel"],
                                                "moving": list(moves)}).fetchall()
        for o in neighbors:
            if o["overlaps"]:
                reasons.append(f"{'BLOCKED' if o['status'] == 'blocked' else 'OVERLAP'}:{moved_id}↔{o['slot_id']}")
            elif (moved["channel"].startswith("LIVE") and o["status"] != "blocked"
                  and o["team_id"] != moved["team_id"] and o["gap_min"] < 10):
                reasons.append(f"GAP:{moved_id}↔{o['slot_id']}({int(o['gap_min'])}분)")
    hours_left = round((target["start_at"] - cr["requested_at"]).total_seconds() / 3600, 1)
    if reasons:
        verdict, reasons = "reject", sorted(reasons)
    elif cr["kind"] == "swap":
        verdict, reasons = "needs_approval", ["SWAP"]
    elif hours_left < 24:
        verdict, reasons = "needs_approval", [f"UNDER_24H({hours_left:.1f}시간)"]
    else:
        verdict = "auto_confirm"
    return {"cr_id": cr_id, "kind": cr["kind"], "slot_id": cr["slot_id"], "program": target["program"],
            "status": cr["status"], "verdict": verdict, "reasons": reasons, "hours_left": hours_left,
            "moves": {k: [v[0].isoformat(timespec="minutes"), v[1].isoformat(timespec="minutes")] for k, v in moves.items()}}


# ---------------------------------------------------------------------------
# S3. 반영과 반려 (트랜잭션)
# ---------------------------------------------------------------------------
def apply_change(conn: psycopg.Connection, cr_id: str, actor: str, approved_by: str | None = None) -> dict:
    """변경 요청을 편성표에 반영합니다. 편성 수정 · 요청 상태 · 감사 기록이 한 트랜잭션으로 묶입니다.

    쓰기 직전에 다시 심사합니다. 멈춰 있던 동안 편성표가 바뀌었을 수 있기 때문입니다.
    반영하지 못하면 {"applied": False, "reason": 코드}를 돌려주고 아무것도 바꾸지 않습니다.
    """
    with conn.transaction():
        cr = conn.execute("SELECT * FROM change_requests WHERE cr_id = %s FOR UPDATE", [cr_id]).fetchone()
        if cr is None:
            return {"applied": False, "cr_id": cr_id, "reason": "UNKNOWN_CR"}
        if cr["status"] != "pending":
            return {"applied": False, "cr_id": cr_id, "reason": "ALREADY_DECIDED", "status": cr["status"]}
        verdict = judge_change_request(conn, cr_id)
        if verdict["verdict"] == "reject":
            return {"applied": False, "cr_id": cr_id, "reason": "REJECTED_BY_RULE", "reasons": verdict["reasons"]}
        if verdict["verdict"] == "needs_approval" and not approved_by:
            return {"applied": False, "cr_id": cr_id, "reason": "APPROVAL_REQUIRED", "reasons": verdict["reasons"]}
        changes = []
        moves = planned_moves(conn, cr)
        before = {sid: conn.execute("SELECT start_at, end_at FROM slots WHERE slot_id = %s", [sid]).fetchone() for sid in moves}
        for slot_id, (new_start, new_end) in moves.items():
            conn.execute("UPDATE slots SET start_at = %s, end_at = %s WHERE slot_id = %s", [new_start, new_end, slot_id])
            changes.append({"slot_id": slot_id, "from": before[slot_id]["start_at"].isoformat(timespec="minutes"),
                            "to": new_start.isoformat(timespec="minutes")})
        if cr["kind"] == "cancel":
            conn.execute("UPDATE slots SET status = 'cancelled' WHERE slot_id = %s", [cr["slot_id"]])
            changes.append({"slot_id": cr["slot_id"], "from": "confirmed", "to": "cancelled"})
        decided_by = approved_by or "auto"
        conn.execute("UPDATE change_requests SET status = 'approved', decided_by = %s, decided_at = now() WHERE cr_id = %s",
                     [decided_by, cr_id])
        conn.execute("INSERT INTO audit_log (cr_id, action, actor, detail) VALUES (%s, 'APPLIED', %s, %s)",
                     [cr_id, actor, json.dumps({"decided_by": decided_by, "changes": changes}, ensure_ascii=False)])
    return {"applied": True, "cr_id": cr_id, "decided_by": decided_by, "changes": changes}


def reject_change(conn: psycopg.Connection, cr_id: str, actor: str, reason: str) -> dict:
    """변경 요청을 반려로 기록합니다. 편성표는 바꾸지 않습니다. 이미 결정된 요청은 다시 기록하지 않습니다."""
    with conn.transaction():
        cr = conn.execute("SELECT status FROM change_requests WHERE cr_id = %s FOR UPDATE", [cr_id]).fetchone()
        if cr is None:
            return {"rejected": False, "cr_id": cr_id, "reason": "UNKNOWN_CR"}
        if cr["status"] != "pending":
            return {"rejected": False, "cr_id": cr_id, "reason": "ALREADY_DECIDED", "status": cr["status"]}
        conn.execute("UPDATE change_requests SET status = 'rejected', decided_by = %s, decided_at = now() WHERE cr_id = %s",
                     [actor, cr_id])
        conn.execute("INSERT INTO audit_log (cr_id, action, actor, detail) VALUES (%s, 'REJECTED', %s, %s)",
                     [cr_id, actor, json.dumps({"reason": reason}, ensure_ascii=False)])
    return {"rejected": True, "cr_id": cr_id, "decided_by": actor, "reason": reason}


# ---------------------------------------------------------------------------
# S4. 규정 검색 (pgvector)
# ---------------------------------------------------------------------------
def embed(text: str) -> list[float]:
    """글 하나를 256차원 벡터로 바꿉니다(제공). 실제 OpenAI 임베딩 API를 부릅니다 — schedule_model.embed_texts."""
    return embed_texts([text])[0]


def vector_literal(vec: list[float]) -> str:
    return "[" + ",".join(str(v) for v in vec) + "]"


def split_policy_articles(path: Path = DATA_DIR / "policy" / "schedule_change_policy.md") -> list[dict]:
    """규정 문서를 조문 단위로 자릅니다(제공). '## 제N조 제목' 줄이 경계입니다."""
    chunks = []
    for part in re.split(r"\n(?=## 제\d+조)", path.read_text(encoding="utf-8")):
        m = re.match(r"## (제\d+조) (.+)\n", part)
        if m:
            chunks.append({"article": m.group(1), "title": m.group(2).strip(), "body": part[m.end():].strip().replace("**", "")})
    return chunks


def index_policy(conn: psycopg.Connection) -> int:
    """조문을 임베딩과 함께 policy_chunks에 넣습니다. 다시 부르면 지우고 새로 넣습니다. 임베딩은 조문 전체를 한 번에 요청합니다."""
    conn.execute("TRUNCATE policy_chunks RESTART IDENTITY")
    chunks = split_policy_articles()
    vectors = embed_texts([f"{c['title']} {c['body']}" for c in chunks])  # API 호출 1번
    for c, vec in zip(chunks, vectors):
        conn.execute("INSERT INTO policy_chunks (article, title, body, embedding) VALUES (%s, %s, %s, %s::vector)",
                     [c["article"], c["title"], c["body"], vector_literal(vec)])
    return len(chunks)


def search_policy(conn: psycopg.Connection, query: str, k: int = 2, max_distance: float = 0.5) -> dict:
    """질문과 코사인 거리(<=>)가 가까운 조문 k개. 거리가 max_distance보다 멀면 규정에 없는 내용으로 봅니다."""
    rows = conn.execute(
        "SELECT article, title, body, round((embedding <=> %(q)s::vector)::numeric, 3) AS distance"
        " FROM policy_chunks ORDER BY embedding <=> %(q)s::vector LIMIT %(k)s",
        {"q": vector_literal(embed(query)), "k": k}).fetchall()
    hits = [{**r, "distance": float(r["distance"])} for r in rows if float(r["distance"]) <= max_distance]
    return {"query": query, "hits": hits,
            "note": "" if hits else "규정에 없는 내용입니다. 추측하지 말고 편성 책임자에게 확인하세요."}


def slot_row(conn: psycopg.Connection, slot_id: str) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM slots WHERE slot_id = %s", [slot_id]).fetchone()
    return {**row, "start_at": row["start_at"].isoformat(timespec="minutes"), "end_at": row["end_at"].isoformat(timespec="minutes")}
