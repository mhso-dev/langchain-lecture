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
    """애플리케이션 1차 읽기 전용 SQL 가드레일입니다."""
    # TODO 1: 읽기 전용 SQL 검증 및 LIMIT 강제 로직을 구현하세요.
    # ① 핵심 API/패턴: 주석(-- / /*...*/) 제거 -> SELECT/WITH 시작 확인 -> 다중 구문(;) 및 FORBIDDEN_SQL_PATTERN 차단 -> LIMIT_PATTERN 검사/자동 부여
    # ② 반환/계약: (ok: bool, safe_sql: str, reason: str) 3-튜플 반환 (허용 시 ok=True, safe_sql에 LIMIT <= max_limit 보장; 차단 시 ok=False, safe_sql="")
    # ③ 통과 확인: "DROP TABLE orders"는 (False, "", ...), "SELECT * FROM accounts"는 (True, "... LIMIT 50", ...) 반환
    _ = (raw_sql, max_limit)
    return False, "", "TODO 1: validate_readonly_sql을 구현하세요."


def open_readonly_sqlite(db_path: Path) -> sqlite3.Connection:
    """SQLite 엔진 수준의 읽기 전용(mode=ro) 연결을 엽니다."""
    # TODO 2: SQLite URI 모드(file:<절대경로>?mode=ro, uri=True)로 읽기 전용 연결을 열고 row_factory=sqlite3.Row를 설정하세요.
    # ① 핵심 API/패턴: conn = sqlite3.connect(f"file:{db_path.resolve()}?mode=ro", uri=True); conn.row_factory = sqlite3.Row
    # ② 반환/계약: sqlite3.Connection 반환 (해당 연결로 INSERT/UPDATE/DELETE 실행 시 sqlite3.OperationalError 발생)
    # ③ 통과 확인: SELECT 조회는 성공하고 쓰기 쿼리는 DB 엔진 수준에서 차단되면 통과합니다.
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
    """FastAPI 서버 기동·종료 시 내장 SQLite 시드 DB와 에이전트·스레드 상태를 초기화·정리합니다."""
    # TODO 3: 서버 기동 시 내장 SQLite 4테이블 시드(accounts, subscriptions, usage_events, promo_coupons)와
    #         Text-to-SQL + HITL 쿠폰 발급 에이전트(app_instance.state.agent)를 초기화하세요.
    # ① 핵심 API/패턴: 시드 테이블 생성 후 seed_counts 기록, create_agent(..., checkpointer=InMemorySaver(), middleware=[HumanInTheLoopMiddleware(...)])
    # ② 반환/계약: app_instance.state.seed_counts(4테이블 건수), agent, thread_owners, thread_locks, thread_status, in_flight_threads 준비
    # ③ 통과 확인: GET /health 응답에서 status=="ok" 및 4테이블 seed_counts > 0 확인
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
    """요청 헤더(X-User-Id) 기반 세션 인증을 강제합니다."""
    # TODO 4: X-User-Id 헤더가 None이거나 공백뿐이면 HTTPException(401)을 발생시키세요 (기본 구현 제공 · 필요 시 확장).
    # ① 핵심 API/패턴: FastAPI Header(default=None) + HTTPException(status_code=401, detail=...)
    # ② 반환/계약: 유효한 사용자 ID 문자열(공백 제거) 반환, 누락 시 HTTP 401
    # ③ 통과 확인: 헤더 없이 GET /api/coupons 호출 시 401, X-User-Id: user_a 헤더 포함 시 200 반환
    if not x_user_id or not x_user_id.strip():
        raise HTTPException(status_code=401, detail="인증 헤더(X-User-Id)가 필요합니다.")
    return x_user_id.strip()


def verify_thread_ownership(thread_id: str, user_id: str) -> dict:
    """스레드 소유권을 검증하고 LangGraph 실행 설정(configurable.thread_id)을 반환합니다."""
    # TODO 5: app.state.thread_owners에 최초 요청자를 등록하고, 다른 user_id가 접근하면 HTTPException(403)을 발생시키세요.
    # ① 핵심 API/패턴: owners = app.state.thread_owners; owners.setdefault(thread_id, user_id); 불일치 시 raise HTTPException(403, ...)
    # ② 반환/계약: {"configurable": {"thread_id": thread_id}} 딕셔너리 반환 (타 사용자 접근 시 HTTP 403)
    # ③ 통과 확인: user_a가 연 스레드에 user_b가 접근하면 HTTP 403 반환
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
    """소유권 검증 및 충돌(409) 방어 후 SSE(text/event-stream)로 에이전트 실행 이벤트를 스트리밍합니다."""
    # TODO 6: 소유권 검증 -> 스레드별 asyncio.Lock 충돌(409) 검사 -> StreamingResponse(media_type='text/event-stream')를 구현하세요.
    # ① 핵심 API/패턴: verify_thread_ownership + async with get_thread_lock(tid) + async def event_generator() + sse_frame({...})
    # ② 반환/계약: SSE 프레임 규격 step/tool/token/interrupt/done 전송, in_flight 또는 pending 충돌 시 HTTP 409,
    #              응답 헤더 Cache-Control: no-cache, X-Accel-Buffering: no 포함
    # ③ 통과 확인: 정상 스트림 200(text/event-stream), 승인 대기(pending) 중 재호출 시 409 반환
    _ = (payload, user_id, StreamingResponse, sse_frame)
    raise HTTPException(status_code=501, detail="TODO 6: SSE 스트리밍 엔드포인트를 구현하세요.")


@app.post("/api/threads/{thread_id}/resume")
async def resume_thread(thread_id: str, body: ResumeDecisionRequest, user_id: str = Depends(require_user_session)):
    """스레드별 asyncio.Lock 안에서 원자적으로 HITL 승인/반려를 재개하고 중복 승인(409)을 차단합니다."""
    # TODO 7: 스레드별 asyncio.Lock 임계 구역 안에서 pending 검사 -> 상태 전이 -> Command(resume=...) 재개를 구현하세요.
    # ① 핵심 API/패턴: cfg = verify_thread_ownership(thread_id, user_id); async with get_thread_lock(thread_id):
    #                  pending interrupt 및 thread_status == "pending" 확인 -> ainvoke(Command(resume={"decisions": body.decisions}), config=cfg)
    # ② 반환/계약: 이미 처리되었거나 pending이 없으면 HTTP 409, 정상 처리 시 최종 상태 dict 반환
    # ③ 통과 확인: 동시 2건 /resume 호출 시 정확히 [200, 409] 응답 및 promo_coupons 원장 1건만 커밋
    _ = (thread_id, body, user_id, get_thread_lock)
    raise HTTPException(status_code=501, detail="TODO 7: HITL /resume 엔드포인트를 구현하세요.")
