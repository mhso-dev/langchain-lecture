"""MP-13 · B2B SaaS 구독 매출·이탈 분석 Text-to-SQL & FastAPI 실시간 SSE 백엔드 (완성본)

노트북은 이 앱을 직접 불러옵니다. 먼저 시드와 읽기 전용 검사를 마치세요. 실제 모델을 연결한 요청은 과금됩니다.
별도 터미널에서 확인할 때만 실행: uv run uvicorn mp13_sales_sse_api:app --app-dir apps/mini-projects --reload --port 8013
확인: http://127.0.0.1:8013/docs · http://127.0.0.1:8013/health

핵심 구현 요소 (Unit 08 Text-to-SQL + Unit 09 FastAPI lifespan/SSE/소유권/HITL):
  1) 다중 테이블 B2B SaaS 로컬 내장 SQLite 분석 엔진 시드 (PostgreSQL 전환은 확장 미션 어댑터로 교체)
  2) 읽기 전용 SQL 가드레일(DDL/DML 차단 + 다중 구문 차단 + LIMIT 강제 + fetchmany(50) 상한 + SQLite mode=ro 2중 방어)
  3) 프로모션 쿠폰 발급 트랜잭션 도구(issue_retention_coupon) + HumanInTheLoopMiddleware 승인 게이트
  4) FastAPI lifespan + 실습용 사용자 ID 헤더 X-User-Id 확인(401) + 스레드 소유권 격리(403)
  5) text/event-stream SSE 진행·도구·토큰·interrupt 프레임 전송 + 스레드별 asyncio.Lock 원자적 /resume 409 방어

노트북 Step 3~4에서는 서로 다른 thread_id로 세 요청을 비교합니다.
11월 AT_RISK 고객사 조회는 바로 완료됩니다. SAAS-101의 15% 쿠폰은 승인하고
SAAS-103의 20% 쿠폰은 반려한 뒤 각 요청 전후의 /api/coupons 건수 차이를 확인하세요.
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile
import uuid

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessageChunk, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from pydantic import BaseModel, Field

from langchain_lecture import load_course_env
from langchain_lecture.post_mid_db import KoreanPIIStreamMasker, mask_korean_pii

load_course_env()
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

# ── 1) 읽기 전용 SQL 가드레일 규칙 ──
FORBIDDEN_SQL_PATTERN = re.compile(
    r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|PRAGMA|ATTACH|DETACH|REPLACE|CREATE|TRUNCATE|VACUUM|REINDEX)\b",
    re.IGNORECASE,
)
LIMIT_PATTERN = re.compile(r"\bLIMIT\s+(\d+)\b", re.IGNORECASE)
MAX_SQL_LIMIT = 50


def validate_readonly_sql(raw_sql: str, max_limit: int = MAX_SQL_LIMIT) -> tuple[bool, str, str]:
    """SQL 문장을 검증해 (통과여부, 안전SQL 또는 빈문자열, 메시지)를 반환합니다."""
    cleaned = re.sub(r"--[^\n]*", " ", raw_sql)
    cleaned = re.sub(r"/\*.*?\*/", " ", cleaned, flags=re.DOTALL).strip()
    cleaned = cleaned.rstrip(";").strip()
    if not cleaned:
        return False, "", "빈 SQL 문장입니다."
    if ";" in cleaned:
        return False, "", "다중 SQL 구문(;)은 보안상 허용되지 않습니다."
    if not re.match(r"^(SELECT|WITH)\b", cleaned, flags=re.IGNORECASE):
        return False, "", "읽기 전용 조회(SELECT 또는 WITH)만 허용됩니다."
    m_forbid = FORBIDDEN_SQL_PATTERN.search(cleaned)
    if m_forbid:
        return False, "", f"금지된 DDL/DML 키워드({m_forbid.group(1).upper()})가 감지되어 차단되었습니다."

    m_lim = LIMIT_PATTERN.search(cleaned)
    if m_lim:
        req_lim = int(m_lim.group(1))
        if req_lim > max_limit:
            cleaned = LIMIT_PATTERN.sub(f"LIMIT {max_limit}", cleaned, count=1)
    else:
        cleaned = f"{cleaned} LIMIT {max_limit}"
    return True, cleaned, "OK"


# ── 2) B2B SaaS 4테이블 시드 DB 생성 & 읽기 전용 연결 ──
def seed_saas_analytics_db(db_path: Path) -> dict[str, int]:
    """컨테이너 없이도 즉시 실행 가능한 B2B SaaS 구독 매출·이탈 SQLite DB를 초기화합니다."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE accounts (
            account_id TEXT PRIMARY KEY,
            company_name TEXT NOT NULL,
            tier TEXT NOT NULL,
            industry TEXT NOT NULL,
            status TEXT NOT NULL
        );

        CREATE TABLE subscriptions (
            sub_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL REFERENCES accounts(account_id),
            billing_month TEXT NOT NULL,
            mrr_krw INTEGER NOT NULL,
            seats INTEGER NOT NULL
        );

        CREATE TABLE churn_events (
            event_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL REFERENCES accounts(account_id),
            reported_month TEXT NOT NULL,
            reason_code TEXT NOT NULL,
            risk_score REAL NOT NULL
        );

        CREATE TABLE promo_coupons (
            coupon_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL REFERENCES accounts(account_id),
            discount_pct INTEGER NOT NULL,
            reason TEXT NOT NULL,
            approved_by TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """
    )

    accounts = [
        ("SAAS-101", "핀플로우랩", "ENTERPRISE", "Fintech", "AT_RISK"),
        ("SAAS-102", "클라우드브릿지", "ENTERPRISE", "Logistics", "ACTIVE"),
        ("SAAS-103", "리테일펄스", "GROWTH", "Commerce", "AT_RISK"),
        ("SAAS-104", "메디링크AI", "GROWTH", "Healthcare", "ACTIVE"),
        ("SAAS-105", "에듀스파크", "STARTER", "EdTech", "CHURNED"),
        ("SAAS-106", "데이터하버", "ENTERPRISE", "Fintech", "ACTIVE"),
    ]
    cur.executemany("INSERT INTO accounts VALUES (?, ?, ?, ?, ?)", accounts)

    subscriptions = [
        ("SUB-01", "SAAS-101", "2026-10", 4_200_000, 60),
        ("SUB-02", "SAAS-101", "2026-11", 4_200_000, 60),
        ("SUB-03", "SAAS-102", "2026-10", 5_500_000, 80),
        ("SUB-04", "SAAS-102", "2026-11", 5_800_000, 85),
        ("SUB-05", "SAAS-103", "2026-10", 1_800_000, 25),
        ("SUB-06", "SAAS-103", "2026-11", 1_800_000, 25),
        ("SUB-07", "SAAS-104", "2026-10", 2_100_000, 30),
        ("SUB-08", "SAAS-104", "2026-11", 2_400_000, 35),
        ("SUB-09", "SAAS-105", "2026-10", 650_000, 10),
        ("SUB-10", "SAAS-106", "2026-10", 4_900_000, 70),
        ("SUB-11", "SAAS-106", "2026-11", 5_100_000, 72),
    ]
    cur.executemany("INSERT INTO subscriptions VALUES (?, ?, ?, ?, ?)", subscriptions)

    churn_events = [
        ("CH-01", "SAAS-101", "2026-11", "PRICE_SENSITIVITY", 0.87),
        ("CH-02", "SAAS-103", "2026-11", "API_LATENCY", 0.78),
        ("CH-03", "SAAS-105", "2026-10", "BUDGET_CUT", 0.95),
    ]
    cur.executemany("INSERT INTO churn_events VALUES (?, ?, ?, ?, ?)", churn_events)

    conn.commit()
    counts = {
        tbl: cur.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        for tbl in ("accounts", "subscriptions", "churn_events", "promo_coupons")
    }
    conn.close()
    return counts


def open_readonly_sqlite(db_path: Path) -> sqlite3.Connection:
    uri = f"file:{db_path.resolve()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


# ── 3) 에이전트 팩토리 (Text-to-SQL Read 3종 + HITL Coupon Write 1종) ──
def build_saas_copilot_agent(db_path: Path):
    @tool
    def list_saas_tables() -> str:
        """B2B SaaS 분석 DB의 테이블 목록을 조회합니다."""
        with open_readonly_sqlite(db_path) as conn:
            rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()
        return json.dumps({"tables": [r["name"] for r in rows]}, ensure_ascii=False)

    @tool
    def describe_saas_table(table_name: str) -> str:
        """지정한 테이블의 컬럼 스키마와 샘플 2건을 조회합니다."""
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
            return json.dumps({"error": "유효하지 않은 테이블명입니다."}, ensure_ascii=False)
        with open_readonly_sqlite(db_path) as conn:
            cols = [dict(r) for r in conn.execute(f"PRAGMA table_info({table_name})").fetchall()]
            if not cols:
                return json.dumps({"error": f"테이블 {table_name}을 찾을 수 없습니다."}, ensure_ascii=False)
            sample = [dict(r) for r in conn.execute(f"SELECT * FROM {table_name} LIMIT 2").fetchall()]
        return json.dumps(
            {"table": table_name, "columns": [c["name"] for c in cols], "sample_rows": sample},
            ensure_ascii=False,
        )

    @tool
    def execute_readonly_saas_sql(sql: str) -> str:
        """읽기 전용 가드레일을 통과한 SELECT 쿼리만 실행하고 결과를 JSON으로 반환합니다."""
        ok, safe_sql, msg = validate_readonly_sql(sql)
        if not ok:
            return json.dumps({"ok": False, "error": msg}, ensure_ascii=False)
        try:
            with open_readonly_sqlite(db_path) as conn:
                rows = [dict(r) for r in conn.execute(safe_sql).fetchmany(MAX_SQL_LIMIT)]
            return json.dumps(
                {
                    "ok": True,
                    "engine": "local_sqlite_embedded",
                    "executed_sql": safe_sql,
                    "row_cap": MAX_SQL_LIMIT,
                    "row_count": len(rows),
                    "rows": rows,
                },
                ensure_ascii=False,
            )
        except sqlite3.Error as exc:
            return json.dumps({"ok": False, "executed_sql": safe_sql, "error": f"SQL 실행 오류: {exc}"}, ensure_ascii=False)

    @tool
    def issue_retention_coupon(account_id: str, discount_pct: int, reason: str) -> str:
        """[Write · 관리자 승인 필수] 이탈 위험 고객사에 리텐션 할인 쿠폰을 트랜잭션으로 발급합니다."""
        pct = max(5, min(30, int(discount_pct)))
        coupon_id = f"CPN-{uuid.uuid4().hex[:6].upper()}"
        conn = sqlite3.connect(db_path)
        try:
            cur = conn.cursor()
            exists = cur.execute("SELECT company_name FROM accounts WHERE account_id = ?", (account_id,)).fetchone()
            if not exists:
                conn.rollback()
                return json.dumps({"ok": False, "error": f"고객사 {account_id}를 찾을 수 없습니다."}, ensure_ascii=False)
            cur.execute(
                "INSERT INTO promo_coupons (coupon_id, account_id, discount_pct, reason, approved_by) VALUES (?, ?, ?, ?, ?)",
                (coupon_id, account_id, pct, reason, "hitl_manager"),
            )
            conn.commit()
            return json.dumps(
                {
                    "ok": True,
                    "coupon_id": coupon_id,
                    "account_id": account_id,
                    "company_name": exists[0],
                    "discount_pct": pct,
                    "reason": reason,
                },
                ensure_ascii=False,
            )
        except Exception as exc:
            conn.rollback()
            return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)
        finally:
            conn.close()

    model = init_chat_model(
        "openai:gpt-6-luna",
        reasoning_effort="none",
        temperature=0,
        use_responses_api=False,
    )
    return create_agent(
        model=model,
        tools=[list_saas_tables, describe_saas_table, execute_readonly_saas_sql, issue_retention_coupon],
        system_prompt=(
            "당신은 B2B SaaS 구독 매출·이탈 분석 코파일럿입니다. "
            "SQL 조회 전에는 반드시 list_saas_tables 또는 describe_saas_table로 정확한 컬럼명을 확인하고, "
            "execute_readonly_saas_sql에서 SQL 오류가 나면 에러 메시지를 읽어 컬럼명을 수정해 한 번 더 재시도하세요. "
            "데이터 삭제/변조 요청은 절대 수행하지 말고 거절하세요. "
            "고객이 리텐션 프로모션 쿠폰 발급을 요청하면 issue_retention_coupon을 호출하세요 "
            "(실제 DB 반영은 시스템 HITL 승인 후 진행됩니다). 한국어로 간결하고 정확한 수치로 답하세요."
        ),
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "list_saas_tables": False,
                    "describe_saas_table": False,
                    "execute_readonly_saas_sql": False,
                    "issue_retention_coupon": {"allowed_decisions": ["approve", "reject"]},
                }
            )
        ],
        checkpointer=InMemorySaver(),
    )


# ── 4) FastAPI lifespan · 세션 소유권 · SSE · /resume 409 방어 ──
@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    tmp_dir = Path(tempfile.mkdtemp(prefix="mp13_saas_"))
    db_path = tmp_dir / "saas_analytics.sqlite3"
    seed_counts = seed_saas_analytics_db(db_path)

    app_instance.state.tmp_dir = tmp_dir
    app_instance.state.db_path = db_path
    app_instance.state.seed_counts = seed_counts
    app_instance.state.db_backend = "local_sqlite_embedded"
    app_instance.state.db_engine_note = "로컬 내장 SQLite 분석 엔진으로 구동 중 (PostgreSQL 전환은 확장 미션 어댑터로 별도 구현)"
    app_instance.state.agent = build_saas_copilot_agent(db_path)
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


app = FastAPI(title="MP-13 B2B SaaS Text-to-SQL & SSE 코파일럿 API", version="1.0.0", lifespan=lifespan)


class ChatStreamRequest(BaseModel):
    thread_id: str = Field(..., min_length=3, max_length=64)
    message: str = Field(..., min_length=1, max_length=2000)


class ResumeDecisionRequest(BaseModel):
    decisions: list[dict] = Field(..., min_length=1)


def require_user_session(x_user_id: str | None = Header(default=None)) -> str:
    if not x_user_id or not x_user_id.strip():
        raise HTTPException(status_code=401, detail="인증 헤더(X-User-Id)가 필요합니다.")
    return x_user_id.strip()


def verify_thread_ownership(thread_id: str, user_id: str) -> dict:
    owners: dict[str, str] = app.state.thread_owners
    owner = owners.setdefault(thread_id, user_id)
    if owner != user_id:
        raise HTTPException(status_code=403, detail=f"{user_id}는 타인 스레드({thread_id})에 접근할 수 없습니다.")
    return {"configurable": {"thread_id": thread_id}}


def get_thread_lock(thread_id: str) -> asyncio.Lock:
    locks: dict[str, asyncio.Lock] = app.state.thread_locks
    if thread_id not in locks:
        locks[thread_id] = asyncio.Lock()
    return locks[thread_id]


def get_pending_interrupt(cfg: dict) -> dict | None:
    snap = app.state.agent.get_state(cfg)
    intr = snap.tasks[0].interrupts[0] if snap.tasks and snap.tasks[0].interrupts else None
    return {"interrupt_id": intr.id, "hitl_request": intr.value} if intr else None


def sse_frame(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "backend": app.state.db_backend,
        "engine_note": app.state.db_engine_note,
        "seed_counts": app.state.seed_counts,
    }


@app.get("/api/coupons")
async def list_coupons(user_id: str = Depends(require_user_session)):
    with open_readonly_sqlite(app.state.db_path) as conn:
        rows = [
            dict(r)
            for r in conn.execute("SELECT * FROM promo_coupons ORDER BY created_at").fetchmany(MAX_SQL_LIMIT)
        ]
    return {
        "requested_by": user_id,
        "backend": app.state.db_backend,
        "count": len(rows),
        "coupons": rows,
    }


@app.post("/api/chat/stream")
async def chat_stream(payload: ChatStreamRequest, user_id: str = Depends(require_user_session)):
    cfg = verify_thread_ownership(payload.thread_id, user_id)
    thread_lock = get_thread_lock(payload.thread_id)

    async with thread_lock:
        current_status = app.state.thread_status.get(payload.thread_id)
        if (
            payload.thread_id in app.state.in_flight_threads
            or current_status in {"pending", "processing", "in_flight"}
            or get_pending_interrupt(cfg) is not None
        ):
            raise HTTPException(
                status_code=409,
                detail="이미 진행 중이거나 승인 대기 중인 작업이 있습니다. 완료 또는 /resume 처리 후 다시 요청하세요.",
            )
        app.state.in_flight_threads.add(payload.thread_id)
        app.state.thread_status[payload.thread_id] = "in_flight"

    safe_message = mask_korean_pii(payload.message)

    async def event_generator():
        masker = KoreanPIIStreamMasker()
        try:
            yield sse_frame({"type": "step", "node": "session_guard", "detail": f"{user_id} 소유 스레드 검증 통과"})
            async for mode, chunk in app.state.agent.astream(
                {"messages": [HumanMessage(content=safe_message)]},
                config=cfg,
                stream_mode=["messages", "updates"],
            ):
                if mode == "messages":
                    msg_chunk, _meta = chunk
                    if (
                        isinstance(msg_chunk, AIMessageChunk)
                        and not getattr(msg_chunk, "tool_call_chunks", None)
                        and not getattr(msg_chunk, "tool_calls", None)
                    ):
                        raw_tok = msg_chunk.content if isinstance(msg_chunk.content, str) else ""
                        safe_tok = masker.feed(raw_tok)
                        if safe_tok:
                            yield sse_frame({"type": "token", "text": safe_tok})
                elif mode == "updates" and isinstance(chunk, dict):
                    for node_name, node_val in chunk.items():
                        if node_name == "__interrupt__":
                            continue
                        if node_name == "tools" and isinstance(node_val, dict):
                            for t_msg in node_val.get("messages", []):
                                if isinstance(t_msg, ToolMessage):
                                    yield sse_frame({"type": "tool", "tool": t_msg.name})
                        else:
                            yield sse_frame({"type": "step", "node": node_name})

            tail = masker.flush()
            if tail:
                yield sse_frame({"type": "token", "text": tail})

            pending = get_pending_interrupt(cfg)
            if pending is not None:
                app.state.thread_status[payload.thread_id] = "pending"
                yield sse_frame(
                    {
                        "type": "interrupt",
                        "thread_id": payload.thread_id,
                        "interrupt_id": pending["interrupt_id"],
                        "hitl_request": pending["hitl_request"],
                    }
                )
            else:
                app.state.thread_status[payload.thread_id] = "idle"
                yield sse_frame({"type": "done", "thread_id": payload.thread_id})
        finally:
            app.state.in_flight_threads.discard(payload.thread_id)
            if app.state.thread_status.get(payload.thread_id) == "in_flight":
                app.state.thread_status[payload.thread_id] = (
                    "pending" if get_pending_interrupt(cfg) is not None else "idle"
                )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/threads/{thread_id}/resume")
async def resume_thread(
    thread_id: str,
    body: ResumeDecisionRequest,
    user_id: str = Depends(require_user_session),
):
    cfg = verify_thread_ownership(thread_id, user_id)
    thread_lock = get_thread_lock(thread_id)
    async with thread_lock:
        # 임계 구역 안에서 pending 상태 확인 -> 승인/반려 전이 -> 쿠폰 발급 실행을 원자적으로 수행
        pending = get_pending_interrupt(cfg)
        current_status = app.state.thread_status.get(thread_id)
        if thread_id in app.state.in_flight_threads or pending is None or current_status != "pending":
            raise HTTPException(
                status_code=409,
                detail="대기 중인 HITL 요청이 없거나 이미 승인/반려 처리되었습니다.",
            )
        decision_type = str(body.decisions[0].get("type", "approve")).lower()
        if decision_type not in {"approve", "reject"}:
            raise HTTPException(status_code=422, detail="decision type은 approve 또는 reject만 허용됩니다.")

        app.state.thread_status[thread_id] = "processing"
        try:
            state = await app.state.agent.ainvoke(Command(resume={"decisions": body.decisions}), config=cfg)
            app.state.thread_status[thread_id] = "approved" if decision_type == "approve" else "rejected"
        except Exception:
            app.state.thread_status[thread_id] = "pending" if get_pending_interrupt(cfg) is not None else "idle"
            raise

        final_text = mask_korean_pii(str(state["messages"][-1].content))
        return {
            "thread_id": thread_id,
            "backend": app.state.db_backend,
            "status": app.state.thread_status[thread_id],
            "decision": decision_type,
            "response_text": final_text,
        }
