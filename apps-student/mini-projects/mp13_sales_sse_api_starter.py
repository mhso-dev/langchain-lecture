"""MP-13 학생용 스타터 · B2B SaaS 구독 매출·이탈 분석 Text-to-SQL & FastAPI SSE 백엔드

실행: uv run uvicorn mp13_sales_sse_api_starter:app --app-dir apps-student/mini-projects --reload --port 8014
확인: http://127.0.0.1:8014/docs · http://127.0.0.1:8014/health · GET /api/coupons

목표: 아래 7개의 `# TODO` 구간(TODO 1~7)을 직접 구현하여
  1) 읽기 전용 SQL 가드레일(DDL/DML 차단 + 다중 구문 차단 + LIMIT <= 50 강제),
  2) SQLite URI mode=ro 읽기 전용 연결,
  3) FastAPI lifespan 로컬 내장 SQLite 시드 DB·에이전트·잠금 초기화,
  4) X-User-Id 세션 인증(401),
  5) 스레드 소유권 격리(403),
  6) StreamingResponse(media_type='text/event-stream') SSE 프레임 스트리밍,
  7) 스레드별 asyncio.Lock 안에서 원자적으로 pending 검사 -> 상태 전이 -> 쿠폰 발급을 수행하는 /resume(409 방어)
을 완성하세요. (GET /health 및 GET /api/coupons 조회 엔드포인트는 검증 편의상 기본 제공됩니다.)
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
    """TODO 1: 주석 제거 -> SELECT/WITH 시작 검사 -> 다중 구문(;) 및 DDL/DML 차단 -> LIMIT <= max_limit 강제를 구현하세요."""
    _ = (raw_sql, max_limit)
    return False, "", "TODO 1: validate_readonly_sql을 구현하세요."


def open_readonly_sqlite(db_path: Path) -> sqlite3.Connection:
    """TODO 2: SQLite URI 모드(file:<경로>?mode=ro)로 DB 엔진 수준 읽기 전용 연결을 여세요."""
    _ = db_path
    raise NotImplementedError("TODO 2: open_readonly_sqlite를 구현하세요.")


def _init_empty_coupons_table(db_path: Path) -> None:
    """스타터 기본 부팅 시 GET /api/coupons가 바로 동작하도록 최소 promo_coupons 테이블을 준비합니다."""
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS promo_coupons (
            coupon_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL,
            discount_pct INTEGER NOT NULL,
            reason TEXT NOT NULL,
            approved_by TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    """TODO 3: 서버 기동 시 로컬 내장 SQLite 시드 DB(4테이블), 에이전트, thread_owners, thread_locks, thread_status를 초기화하세요."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="mp13_starter_"))
    db_path = tmp_dir / "saas_starter.sqlite3"
    _init_empty_coupons_table(db_path)

    app_instance.state.tmp_dir = tmp_dir
    app_instance.state.db_path = db_path
    app_instance.state.db_backend = "local_sqlite_embedded"
    app_instance.state.seed_counts = {}
    app_instance.state.agent = None
    app_instance.state.thread_owners = {}
    app_instance.state.thread_locks = {}
    app_instance.state.thread_status = {}
    app_instance.state.in_flight_threads = set()
    yield
    if db_path.exists():
        db_path.unlink(missing_ok=True)
    if tmp_dir.exists():
        try:
            tmp_dir.rmdir()
        except OSError:
            pass


app = FastAPI(title="MP-13 SaaS SSE API (Starter)", lifespan=lifespan)


class ChatStreamRequest(BaseModel):
    thread_id: str = Field(..., min_length=3, max_length=64)
    message: str = Field(..., min_length=1, max_length=2000)


class ResumeDecisionRequest(BaseModel):
    decisions: list[dict] = Field(..., min_length=1)


def get_thread_lock(thread_id: str) -> asyncio.Lock:
    """스레드별 asyncio.Lock을 반환합니다 (기본 제공 헬퍼)."""
    locks: dict[str, asyncio.Lock] = app.state.thread_locks
    if thread_id not in locks:
        locks[thread_id] = asyncio.Lock()
    return locks[thread_id]


def sse_frame(payload: dict) -> str:
    """표준 SSE 데이터 프레임('data: {...}\\n\\n')으로 직렬화합니다 (기본 제공 헬퍼)."""
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


def require_user_session(x_user_id: str | None = Header(default=None)) -> str:
    """TODO 4: X-User-Id 헤더가 None이거나 공백뿐이면 HTTPException(401)을 발생시키세요."""
    if not x_user_id or not x_user_id.strip():
        raise HTTPException(status_code=401, detail="인증 헤더(X-User-Id)가 필요합니다.")
    return x_user_id.strip()


def verify_thread_ownership(thread_id: str, user_id: str) -> dict:
    """TODO 5: thread_owners에 최초 요청자를 등록하고, 다른 user_id가 접근하면 HTTPException(403)을 발생시키세요."""
    _ = (thread_id, user_id)
    raise HTTPException(status_code=501, detail="TODO 5: verify_thread_ownership을 구현하세요.")


@app.get("/health")
async def health():
    """기본 제공 헬스 체크 엔드포인트입니다."""
    return {
        "status": "ok",
        "backend": app.state.db_backend,
        "seed_counts": app.state.seed_counts,
    }


@app.get("/api/coupons")
async def list_coupons(user_id: str = Depends(require_user_session)):
    """기본 제공 쿠폰 원장 조회 엔드포인트입니다 (노트북 Step 4 검증에서 승인 전 0건 / 승인 후 1건 확인에 사용)."""
    db_path: Path = app.state.db_path
    conn = sqlite3.connect(f"file:{db_path.resolve()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = [
            dict(r)
            for r in conn.execute("SELECT * FROM promo_coupons ORDER BY created_at").fetchmany(MAX_SQL_LIMIT)
        ]
    finally:
        conn.close()
    return {
        "requested_by": user_id,
        "backend": app.state.db_backend,
        "count": len(rows),
        "coupons": rows,
    }


@app.post("/api/chat/stream")
async def chat_stream(payload: ChatStreamRequest, user_id: str = Depends(require_user_session)):
    """TODO 6: 소유권 검증 -> 대기 중 HITL 409 확인 -> StreamingResponse(media_type='text/event-stream') 구현.

    입출력 SSE 프레임 규격 (각 프레임은 sse_frame({...})로 전송):
      - 단계 진행: {"type": "step", "node": "<노드명>"}
      - 도구 실행: {"type": "tool", "tool": "<도구명>"}
      - 토큰 조각: {"type": "token", "text": "<마스킹된 텍스트 조각>"}
      - 승인 대기: {"type": "interrupt", "thread_id": ..., "interrupt_id": ..., "hitl_request": ...}
      - 완료 종료: {"type": "done", "thread_id": ...}

    구현 골격:
      cfg = verify_thread_ownership(payload.thread_id, user_id)
      thread_lock = get_thread_lock(payload.thread_id)
      # 1) 스트림을 열기 전에 async with thread_lock 안에서 in_flight/pending/interrupt 충돌 시 HTTPException(409) 발생,
      #    통과 시 in_flight_threads.add(tid) 및 thread_status[tid] = "in_flight" 예약
      # 2) async def event_generator(): try 블록에서 astream 토큰 마스킹 전송 후
      #    pending interrupt가 생기면 thread_status[tid] = "pending"(없으면 "idle") 기록, finally에서 in_flight 해제
      # 3) return StreamingResponse(event_generator(), media_type="text/event-stream",
      #        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
    """
    _ = (payload, user_id, StreamingResponse, sse_frame)
    raise HTTPException(status_code=501, detail="TODO 6: SSE 스트리밍 엔드포인트를 구현하세요.")


@app.post("/api/threads/{thread_id}/resume")
async def resume_thread(thread_id: str, body: ResumeDecisionRequest, user_id: str = Depends(require_user_session)):
    """TODO 7: 스레드별 asyncio.Lock 임계 구역 안에서 원자적으로 /resume 처리 및 중복 409 방어 구현.

    구현 골격 (원자적 임계 구역):
      cfg = verify_thread_ownership(thread_id, user_id)
      thread_lock = get_thread_lock(thread_id)
      async with thread_lock:
          # 1) pending interrupt 유무와 app.state.thread_status.get(thread_id) == "pending" 동시 확인
          #    -> 없거나 이미 처리됐으면 HTTPException(status_code=409, ...) 발생
          # 2) decision_type("approve" / "reject") 검증 후 상태 전이("processing" -> "approved"/"rejected")
          # 3) await app.state.agent.ainvoke(Command(resume={"decisions": body.decisions}), config=cfg)
          # 4) 최종 응답 딕셔너리 반환 (동시 2건 호출 시 정확히 [200, 409], 쿠폰 1건만 커밋)
    """
    _ = (thread_id, body, user_id, get_thread_lock)
    raise HTTPException(status_code=501, detail="TODO 7: HITL /resume 엔드포인트를 구현하세요.")
