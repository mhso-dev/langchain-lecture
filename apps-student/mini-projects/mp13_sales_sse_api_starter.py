"""MP-13 학생용 스타터 · B2B SaaS 구독 매출·이탈 분석 Text-to-SQL & FastAPI SSE 백엔드

실행: uv run uvicorn mp13_sales_sse_api_starter:app --app-dir apps-student/mini-projects --reload --port 8014

목표: 아래 6개의 `# TODO` 구간을 직접 구현하여
  1) 읽기 전용 SQL 가드레일(DDL/DML 차단 + 다중 구문 차단 + LIMIT 강제),
  2) SQLite URI mode=ro 읽기 전용 연결,
  3) FastAPI lifespan 리소스 초기화,
  4) X-User-Id 세션 인증(401) 및 스레드 소유권 격리(403),
  5) StreamingResponse(media_type='text/event-stream') SSE 스트리밍,
  6) 중복 승인 409 Conflict 방어 /resume 엔드포인트
를 완성하세요.
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
import json
from pathlib import Path
import re
import sqlite3
import tempfile

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

FORBIDDEN_SQL_PATTERN = re.compile(
    r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|PRAGMA|ATTACH|DETACH|REPLACE|CREATE|TRUNCATE|VACUUM|REINDEX)\b",
    re.IGNORECASE,
)
LIMIT_PATTERN = re.compile(r"\bLIMIT\s+(\d+)\b", re.IGNORECASE)
MAX_SQL_LIMIT = 50


def validate_readonly_sql(raw_sql: str, max_limit: int = MAX_SQL_LIMIT) -> tuple[bool, str, str]:
    """TODO 1: 주석 제거 -> SELECT/WITH 시작 검사 -> 다중 구문(;) 및 DDL/DML 차단 -> LIMIT 강제를 구현하세요."""
    _ = (raw_sql, max_limit)
    return False, "", "TODO 1: validate_readonly_sql을 구현하세요."


def open_readonly_sqlite(db_path: Path) -> sqlite3.Connection:
    """TODO 2: SQLite URI 모드(file:<경로>?mode=ro)로 DB 엔진 수준 읽기 전용 연결을 여세요."""
    _ = db_path
    raise NotImplementedError("TODO 2: open_readonly_sqlite를 구현하세요.")


@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    """TODO 3: 서버 기동 시 임시 SQLite 시드 DB, 에이전트, thread_owners, thread_locks를 app.state에 초기화하세요."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="mp13_starter_"))
    app_instance.state.tmp_dir = tmp_dir
    app_instance.state.thread_owners = {}
    app_instance.state.thread_locks = {}
    yield


app = FastAPI(title="MP-13 SaaS SSE API (Starter)", lifespan=lifespan)


class ChatStreamRequest(BaseModel):
    thread_id: str = Field(..., min_length=3, max_length=64)
    message: str = Field(..., min_length=1, max_length=2000)


class ResumeDecisionRequest(BaseModel):
    decisions: list[dict] = Field(..., min_length=1)


def require_user_session(x_user_id: str | None = Header(default=None)) -> str:
    """TODO 4: X-User-Id 헤더가 비어 있으면 HTTPException(401)을 발생시키세요."""
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id 헤더가 필요합니다.")
    return x_user_id


def verify_thread_ownership(thread_id: str, user_id: str) -> dict:
    """TODO 5: thread_owners에 최초 요청자를 등록하고, 다른 user_id가 접근하면 HTTPException(403)을 발생시키세요."""
    _ = (thread_id, user_id)
    raise HTTPException(status_code=501, detail="TODO 5: verify_thread_ownership을 구현하세요.")


@app.post("/api/chat/stream")
async def chat_stream(payload: ChatStreamRequest, user_id: str = Depends(require_user_session)):
    """TODO 6: 소유권 검증 -> 중복 대기 409 확인 -> StreamingResponse(media_type='text/event-stream')를 구현하세요."""
    _ = (payload, user_id, StreamingResponse, json)
    raise HTTPException(status_code=501, detail="TODO 6: SSE 스트리밍 엔드포인트를 구현하세요.")


@app.post("/api/threads/{thread_id}/resume")
async def resume_thread(thread_id: str, body: ResumeDecisionRequest, user_id: str = Depends(require_user_session)):
    """TODO 7: 스레드 잠금(asyncio.Lock) 안에서 pending interrupt를 확인(없으면 409)하고 Command(resume=...)로 재개하세요."""
    _ = (thread_id, body, user_id, asyncio)
    raise HTTPException(status_code=501, detail="TODO 7: HITL /resume 엔드포인트를 구현하세요.")
