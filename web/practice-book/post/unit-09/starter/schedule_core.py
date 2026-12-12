"""Unit 09 별책 미션 · 편성 변경 승인 API — ① 데이터 계층 (학생용 뼈대)

PostgreSQL에 편성표와 변경 요청을 올리고, 심사(SQL) · 반영(트랜잭션) · 규정 검색(pgvector)을 만듭니다.
TODO(S1)~TODO(S11) 표시가 있는 곳을 단계 순서대로 채웁니다. 한 단계를 끝낼 때마다
    uv run python web/practice-book/post/unit-09/starter/check_acceptance.py --stage S1
처럼 검사기를 돌려 인수 기준을 확인하세요.

    S1  스키마 만들기 · CSV 적재            init_schema · seed
    S2  변경 요청 심사 (SQL)                judge_change_request
    S3  반영과 반려 (트랜잭션)              apply_change · reject_change
    S4  규정 검색 (pgvector)                index_policy · search_policy

접속 정보는 본 교재와 같습니다: 환경변수 COURSE_POSTGRES_URI (없으면 로컬 실습 컨테이너 127.0.0.1:15432).
이 미션의 테이블은 전용 스키마(기본 pb_u09)에만 만듭니다. 다른 단원의 스키마는 건드리지 않습니다.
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

from langchain_lecture.post_mid_db import get_postgres_uri

from schedule_model import EMBED_DIM, embed_texts

DATA_DIR = Path(__file__).resolve().parents[2] / "data"  # web/practice-book/post/data
DEFAULT_SCHEMA = os.environ.get("PB_U09_SCHEMA", "pb_u09")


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
    # TODO(S1): members.csv → users, schedule/broadcast_schedule.csv → slots, schedule/change_requests.csv → change_requests 순서로 넣습니다.
    #   (change_requests는 slots와 users를 참조하므로 순서가 바뀌면 외래 키 오류가 납니다.)
    #   date와 start/end 문자열은 _ts(date, hhmm)으로 timestamp로 바꿉니다. 빈 칸(new_date, swap_with)은 None으로 넣습니다.
    #   값은 SQL 문자열에 끼워 넣지 말고 conn.execute(sql, [값…])의 인자로 넘깁니다.
    #   마지막에 table_counts(conn)을 돌려줍니다.
    raise NotImplementedError("S1 · seed 을(를) 구현하세요")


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
# TODO(S2): 옮겨 갈 자리(new_start~new_end)와 같은 채널·같은 날짜에 있는 '다른 편성'을 찾는 SQL을 쓰세요.
#   인자: %(new_start)s · %(new_end)s · %(channel)s · %(moving)s(지금 옮기는 편성 ID 목록 — 자기 자신은 빼야 합니다)
#   돌려줄 열: slot_id, status, team_id,
#             overlaps (시간이 겹치면 true — 끝나는 시각에 시작하는 것은 겹침이 아님),
#             gap_min  (겹치지 않을 때 두 편성 사이의 간격(분). extract(epoch FROM 차이) / 60)
#   취소된(cancelled) 편성은 이웃으로 보지 않습니다.
NEIGHBOR_SQL = """
SELECT NULL
"""


def planned_moves(conn: psycopg.Connection, cr: dict) -> dict[str, tuple[datetime, datetime]]:
    """이 요청이 반영되면 어느 편성이 어디로 가는지: {slot_id: (새 시작, 새 끝)}. 취소는 옮기는 편성이 없습니다."""
    # TODO(S2): move: {slot_id: (new_start, new_end)}
    #   swap: 두 편성의 현재 (start_at, end_at)을 서로 바꾼 dict 두 개짜리
    #   cancel: 빈 dict
    raise NotImplementedError("S2 · planned_moves 을(를) 구현하세요")


def judge_change_request(conn: psycopg.Connection, cr_id: str) -> dict:
    """규정(BS-POL v1)대로 심사합니다. 표를 바꾸지 않습니다.

    순서: ① 거절 사유(겹침 OVERLAP · 점검 BLOCKED · 전환 간격 GAP) → ② 승인 필요(SWAP · UNDER_24H) → ③ 바로 확정
    """
    # TODO(S2): ① 요청이 없으면 {'cr_id', 'verdict': 'unknown', 'reasons': ['UNKNOWN_CR'], 'status': None}
    #   ② planned_moves()의 편성마다 NEIGHBOR_SQL로 이웃을 찾아 거절 사유를 모읍니다.
    #      겹치면 'OVERLAP:옮긴ID↔이웃ID' (이웃이 blocked면 'BLOCKED:…')
    #      겹치지 않아도 LIVE 채널 · 이웃이 blocked 아님 · 다른 팀 · 간격 10분 미만이면 'GAP:옮긴ID↔이웃ID(5분)'
    #   ③ 사유가 있으면 verdict='reject' (사유는 정렬). 없으면 swap → needs_approval ['SWAP'],
    #      남은 시간(원래 방송 시작 - requested_at) 24시간 미만 → needs_approval ['UNDER_24H(23.7시간)'], 아니면 auto_confirm
    #   반환 키: cr_id, kind, slot_id, program, status, verdict, reasons, hours_left, moves
    raise NotImplementedError("S2 · judge_change_request 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S3. 반영과 반려 (트랜잭션)
# ---------------------------------------------------------------------------
def apply_change(conn: psycopg.Connection, cr_id: str, actor: str, approved_by: str | None = None) -> dict:
    """변경 요청을 편성표에 반영합니다. 편성 수정 · 요청 상태 · 감사 기록이 한 트랜잭션으로 묶입니다.

    쓰기 직전에 다시 심사합니다. 멈춰 있던 동안 편성표가 바뀌었을 수 있기 때문입니다.
    반영하지 못하면 {"applied": False, "reason": 코드}를 돌려주고 아무것도 바꾸지 않습니다.
    """
    # TODO(S3): with conn.transaction(): 안에서 모두 처리합니다. 중간에 예외가 나면 전부 취소됩니다.
    #   ① SELECT … FOR UPDATE로 요청 행을 잠급니다. 없으면 UNKNOWN_CR, pending이 아니면 ALREADY_DECIDED
    #   ② 다시 심사합니다. reject → REJECTED_BY_RULE, needs_approval인데 approved_by가 없으면 APPROVAL_REQUIRED
    #   ③ planned_moves대로 slots를 UPDATE (cancel이면 status='cancelled')
    #   ④ change_requests를 approved로(decided_by = approved_by 또는 'auto'), audit_log에 'APPLIED' 한 줄
    #   성공: {'applied': True, 'cr_id', 'decided_by', 'changes': [{'slot_id','from','to'}]}
    #   실패: {'applied': False, 'cr_id', 'reason': 코드, …} — 이때는 아무것도 바꾸지 않습니다.
    raise NotImplementedError("S3 · apply_change 을(를) 구현하세요")


def reject_change(conn: psycopg.Connection, cr_id: str, actor: str, reason: str) -> dict:
    """변경 요청을 반려로 기록합니다. 편성표는 바꾸지 않습니다. 이미 결정된 요청은 다시 기록하지 않습니다."""
    # TODO(S3): pending인 요청만 rejected로 바꾸고 audit_log에 'REJECTED' 한 줄을 남깁니다. slots는 건드리지 않습니다.
    #   성공: {'rejected': True, 'cr_id', 'decided_by': actor, 'reason'} / 실패: {'rejected': False, 'cr_id', 'reason': 코드}
    raise NotImplementedError("S3 · reject_change 을(를) 구현하세요")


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
    # TODO(S4): TRUNCATE policy_chunks RESTART IDENTITY 로 비운 뒤, split_policy_articles()의 조문마다 한 행씩 넣습니다.
    #   임베딩은 embed_texts([f"{title} {body}" for 조문])으로 한 번에 받습니다(실제 임베딩 API 호출 1번).
    #   받은 벡터를 vector_literal()로 문자열로 바꿔 %s::vector 로 넣습니다. 조문 수를 돌려줍니다.
    raise NotImplementedError("S4 · index_policy 을(를) 구현하세요")


def search_policy(conn: psycopg.Connection, query: str, k: int = 2, max_distance: float = 0.5) -> dict:
    """질문과 코사인 거리(<=>)가 가까운 조문 k개. 거리가 max_distance보다 멀면 규정에 없는 내용으로 봅니다."""
    # TODO(S4): 질문 벡터는 vector_literal(embed(query))입니다(실제 임베딩 API 호출 1번).
    #   ORDER BY embedding <=> %(q)s::vector LIMIT %(k)s — <=>는 코사인 거리(작을수록 가까움)입니다.
    #   거리가 max_distance 이하인 행만 hits에 담습니다(distance는 float, 소수 셋째 자리).
    #   반환: {'query', 'hits': [{'article','title','body','distance'}], 'note'} — hits가 비면 note에 '규정에 없는 내용입니다. …'
    raise NotImplementedError("S4 · search_policy 을(를) 구현하세요")


def slot_row(conn: psycopg.Connection, slot_id: str) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM slots WHERE slot_id = %s", [slot_id]).fetchone()
    return {**row, "start_at": row["start_at"].isoformat(timespec="minutes"), "end_at": row["end_at"].isoformat(timespec="minutes")}
