"""MP-13 · B2B SaaS Text-to-SQL & 쿠폰 HITL 버튼형 Streamlit 콘솔 (인프로세스 ASGITransport 구동)

실행: uv run streamlit run apps/mini-projects/mp13_sales_hitl_console_app.py
- 별도 uvicorn 서버를 띄우지 않아도 `apps/mini-projects/mp13_sales_sse_api.py`의 FastAPI 앱을
  `httpx.ASGITransport`로 인프로세스 호출하여 SSE 스트리밍 + HITL 허용/거절 + SQLite 쿠폰 원장을 실시간 체험합니다.
- 기본은 $0 결정적 인프로세스 모드(RuleChatModel + 실제 SQLite DB + 실제 FastAPI SSE/HITL 라우트),
  사이드바 토글로 실제 gpt-6-luna LLM 모드로도 전환할 수 있습니다.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import json
import re
import sqlite3
import sys
import tempfile
import uuid
from pathlib import Path

import httpx
import streamlit as st
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

from langchain_lecture import load_course_env
from langchain_lecture.fakes import RuleChatModel, make_tool_call_msg

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import mp13_sales_sse_api as api_mod  # noqa: E402

load_course_env()
st.set_page_config(page_title="MP-13 B2B SaaS HITL 콘솔", page_icon="🎟️", layout="wide")


def _run_async(coro):
    """일반 실행 및 Jupyter/AppTest 실행 환경 모두에서 안전하게 코루틴을 실행합니다."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, coro).result()


def _build_deterministic_mp13_agent(db_path: Path):
    """MP-13 백엔드와 동일한 SQLite 읽기/쿠폰 쓰기 도구 + HumanInTheLoopMiddleware를 $0 결정적 모델로 구동합니다."""

    @tool
    def list_saas_tables() -> str:
        """B2B SaaS 분석 DB의 테이블 목록을 조회합니다."""
        with api_mod.open_readonly_sqlite(db_path) as conn:
            rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()
        return json.dumps({"tables": [r["name"] for r in rows]}, ensure_ascii=False)

    @tool
    def describe_saas_table(table_name: str) -> str:
        """지정한 테이블의 컬럼 스키마와 샘플 2건을 조회합니다."""
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
            return json.dumps({"error": "유효하지 않은 테이블명입니다."}, ensure_ascii=False)
        with api_mod.open_readonly_sqlite(db_path) as conn:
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
        ok, safe_sql, msg = api_mod.validate_readonly_sql(sql)
        if not ok:
            return json.dumps({"ok": False, "error": msg}, ensure_ascii=False)
        try:
            with api_mod.open_readonly_sqlite(db_path) as conn:
                rows = [dict(r) for r in conn.execute(safe_sql).fetchmany(api_mod.MAX_SQL_LIMIT)]
            return json.dumps(
                {
                    "ok": True,
                    "engine": "local_sqlite_embedded",
                    "executed_sql": safe_sql,
                    "row_cap": api_mod.MAX_SQL_LIMIT,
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

    def route_rule(messages):
        last = messages[-1]
        human_texts = [str(m.content) for m in messages if isinstance(m, HumanMessage)]
        question = human_texts[-1] if human_texts else ""

        if isinstance(last, ToolMessage):
            content_str = str(last.content)
            if last.name == "execute_readonly_saas_sql":
                data = json.loads(content_str)
                if not data.get("ok"):
                    return f"읽기 전용 SQL 가드레일 차단: {data.get('error')}"
                top_lines = [
                    f"- **{r['company_name']}** (`{r['account_id']}`): 누적 MRR `{int(r['total_mrr']):,}원`"
                    for r in data.get("rows", [])
                ]
                return "📊 읽기 전용 매출 Top 3 조회 완료 (HITL 중단 없이 즉시 통과):\n" + "\n".join(top_lines)
            if last.name == "issue_retention_coupon":
                if "rejected" in content_str.lower() or "반려" in content_str or "거절" in content_str or not content_str.strip().startswith("{"):
                    return f"❌ 담당자가 VIP 쿠폰 발급을 거절했습니다. DB 원장(`promo_coupons`) 변경 0건을 유지합니다. ({content_str})"
                data = json.loads(content_str)
                if data.get("ok"):
                    return (
                        f"✅ VIP 리텐션 쿠폰 발급 완료: `{data['coupon_id']}` · 고객사 `{data['company_name']}` "
                        f"(`{data['account_id']}`) · 할인율 **{data['discount_pct']}%** (DB 원장 기록 완료)"
                    )
                return f"쿠폰 발급 실패: {data.get('error')}"

        if any(k in question for k in ("쿠폰", "할인", "VIP", "발급")):
            return make_tool_call_msg(
                "issue_retention_coupon",
                {
                    "account_id": "SAAS-101",
                    "discount_pct": 20,
                    "reason": "VIP 이탈 위험 고객(핀플로우랩) 20% 리텐션 할인 쿠폰",
                },
                f"call_cpn_{uuid.uuid4().hex[:6]}",
            )

        sql = (
            "SELECT a.account_id, a.company_name, SUM(s.mrr_krw) AS total_mrr "
            "FROM accounts a JOIN subscriptions s ON a.account_id = s.account_id "
            "GROUP BY a.account_id, a.company_name ORDER BY total_mrr DESC LIMIT 3"
        )
        return make_tool_call_msg(
            "execute_readonly_saas_sql",
            {"sql": sql},
            f"call_sql_{uuid.uuid4().hex[:6]}",
        )

    return create_agent(
        model=RuleChatModel(rules=[(lambda _msgs: True, route_rule)]),
        tools=[list_saas_tables, describe_saas_table, execute_readonly_saas_sql, issue_retention_coupon],
        system_prompt="B2B SaaS 구독 매출·이탈 분석 코파일럿 (인프로세스 결정적 모드)",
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


def init_inprocess_backend(use_live_llm: bool) -> dict:
    """세션 전용 임시 SQLite DB와 MP-13 에이전트 컨텍스트를 초기화합니다."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="mp13_console_"))
    db_path = tmp_dir / "saas_analytics.sqlite3"
    seed_counts = api_mod.seed_saas_analytics_db(db_path)
    agent = api_mod.build_saas_copilot_agent(db_path) if use_live_llm else _build_deterministic_mp13_agent(db_path)
    return {
        "tmp_dir": tmp_dir,
        "db_path": db_path,
        "seed_counts": seed_counts,
        "db_backend": "local_sqlite_embedded",
        "db_engine_note": "인프로세스 ASGITransport + 로컬 SQLite 분석 엔진",
        "agent": agent,
        "thread_owners": {},
        "thread_status": {},
        "in_flight_threads": set(),
    }


def _bind_backend_state(ctx: dict) -> None:
    """FastAPI 앱의 state를 현재 Streamlit 세션의 격리된 컨텍스트에 연결합니다."""
    api_mod.app.state.tmp_dir = ctx["tmp_dir"]
    api_mod.app.state.db_path = ctx["db_path"]
    api_mod.app.state.seed_counts = ctx["seed_counts"]
    api_mod.app.state.db_backend = ctx["db_backend"]
    api_mod.app.state.db_engine_note = ctx["db_engine_note"]
    api_mod.app.state.agent = ctx["agent"]
    api_mod.app.state.thread_owners = ctx["thread_owners"]
    api_mod.app.state.thread_locks = {}
    api_mod.app.state.thread_status = ctx["thread_status"]
    api_mod.app.state.in_flight_threads = ctx["in_flight_threads"]


async def _call_chat_stream(ctx: dict, user_id: str, thread_id: str, message: str) -> list[dict]:
    _bind_backend_state(ctx)
    transport = httpx.ASGITransport(app=api_mod.app)
    events: list[dict] = []
    async with httpx.AsyncClient(transport=transport, base_url="http://inprocess", timeout=60.0) as client:
        async with client.stream(
            "POST",
            "/api/chat/stream",
            json={"thread_id": thread_id, "message": message},
            headers={"X-User-Id": user_id},
        ) as resp:
            if resp.status_code >= 400:
                detail = (await resp.aread()).decode("utf-8", errors="replace")
                return [{"type": "error", "detail": f"HTTP {resp.status_code}: {detail}"}]
            buffer = ""
            async for text in resp.aiter_text():
                buffer += text
                *frames, buffer = buffer.split("\n\n")
                for frame in frames:
                    if frame.startswith("data: "):
                        events.append(json.loads(frame[len("data: ") :]))
    return events


async def _call_resume(ctx: dict, user_id: str, thread_id: str, decision: dict) -> tuple[int, dict]:
    _bind_backend_state(ctx)
    transport = httpx.ASGITransport(app=api_mod.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://inprocess", timeout=60.0) as client:
        resp = await client.post(
            f"/api/threads/{thread_id}/resume",
            json={"decisions": [decision]},
            headers={"X-User-Id": user_id},
        )
        return resp.status_code, resp.json()


async def _call_list_coupons(ctx: dict, user_id: str) -> list[dict]:
    _bind_backend_state(ctx)
    transport = httpx.ASGITransport(app=api_mod.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://inprocess", timeout=30.0) as client:
        resp = await client.get("/api/coupons", headers={"X-User-Id": user_id})
        if resp.status_code == 200:
            return resp.json().get("coupons", [])
        return []


with st.sidebar:
    st.header("⚙️ MP-13 인프로세스 콘솔 설정")
    user_id = st.text_input("X-User-Id (세션 인증)", value="sales_mgr_hana")
    use_live_llm = st.toggle(
        "실제 LLM (gpt-6-luna)",
        value=False,
        help="끄면 API 비용 $0 결정적 모드로 실제 SQLite + FastAPI SSE/HITL 파이프라인을 검증합니다.",
    )
    st.divider()
    st.subheader("🎯 원클릭 프리셋 질문")
    st.caption("매출 조회에는 승인 카드가 뜨지 않습니다. SAAS-101의 20% 쿠폰을 승인한 뒤 새 세션에서 같은 요청을 거절해 발급 건수를 비교하세요.")
    btn_read = st.button("📊 읽기 전용 매출 Top 조회 — 즉시 통과", key="btn_preset_read", width="stretch")
    btn_coupon = st.button("🎟️ 고액 VIP 할인 쿠폰 발급 — HITL 승인 대기", key="btn_preset_coupon", width="stretch")
    btn_reset = st.button("🔄 새 세션 초기화", key="btn_reset", width="stretch")

if btn_reset or st.session_state.get("mode") != use_live_llm or "backend_ctx" not in st.session_state:
    st.session_state.mode = use_live_llm
    st.session_state.backend_ctx = init_inprocess_backend(use_live_llm)
    st.session_state.thread_seq = 0
    st.session_state.active_thread_id = None
    st.session_state.pending = None
    st.session_state.chat = []
    st.session_state.rejected_count = 0
    st.session_state.last_events = []
    st.session_state.issued_coupons = _run_async(_call_list_coupons(st.session_state.backend_ctx, user_id))


def run_query(prompt_text: str) -> None:
    st.session_state.thread_seq += 1
    tid = f"mp13-th-{st.session_state.thread_seq:03d}"
    st.session_state.active_thread_id = tid
    st.session_state.chat.append(("user", f"[`{tid}`] {prompt_text}"))
    events = _run_async(_call_chat_stream(st.session_state.backend_ctx, user_id, tid, prompt_text))
    st.session_state.last_events = events
    tokens = "".join(e.get("text", "") for e in events if e.get("type") == "token")
    intr = next((e for e in events if e.get("type") == "interrupt"), None)
    err = next((e for e in events if e.get("type") == "error"), None)
    if err:
        st.session_state.chat.append(("assistant", f"⚠️ {err['detail']}"))
    elif intr:
        st.session_state.pending = intr
        st.session_state.chat.append(
            ("assistant", tokens or "⏸️ 고액 VIP 할인 쿠폰 발급 요청이 관리자 HITL 승인 대기 상태에 들어갔습니다.")
        )
    else:
        st.session_state.chat.append(("assistant", tokens or "(응답 완료)"))
    st.session_state.issued_coupons = _run_async(_call_list_coupons(st.session_state.backend_ctx, user_id))


def submit_hitl(decision: dict) -> None:
    tid = st.session_state.active_thread_id
    status_code, body = _run_async(_call_resume(st.session_state.backend_ctx, user_id, tid, decision))
    st.session_state.pending = None
    if decision.get("type") == "reject" and status_code == 200:
        st.session_state.rejected_count += 1
    st.session_state.chat.append(
        (
            "assistant",
            f"**[HTTP {status_code} · {body.get('decision', decision.get('type'))}]** {body.get('response_text', body)}",
        )
    )
    st.session_state.issued_coupons = _run_async(_call_list_coupons(st.session_state.backend_ctx, user_id))


if btn_read and st.session_state.pending is None:
    run_query("누적 MRR 상위 3개 고객사 매출을 조회해 주세요.")
    st.rerun()

if btn_coupon and st.session_state.pending is None:
    run_query("이탈 위험 VIP 고객사 SAAS-101(핀플로우랩)에 20% 리텐션 할인 쿠폰을 발급해 주세요.")
    st.rerun()

st.title("🎟️ MP-13 B2B SaaS Text-to-SQL & 쿠폰 HITL 콘솔")
st.caption(
    "`mp13_sales_sse_api.py`를 `ASGITransport`로 인프로세스 구동합니다 · "
    "읽기 전용 SQL은 즉시 통과하고, 고액 VIP 쿠폰 발급은 허용/거절 버튼 승인 후에만 DB 원장에 반영됩니다."
)

# ── 상단 메트릭 ──
m1, m2, m3, m4 = st.columns(4)
m1.metric("구동 방식", "⚡ 인프로세스 ASGI ($0)" if not use_live_llm else "🌐 인프로세스 ASGI (LLM)")
m2.metric("발급 쿠폰 원장 (issued_coupons)", len(st.session_state.issued_coupons))
m3.metric("거절 차단 건수", st.session_state.rejected_count)
m4.metric("HITL 대기 상태", "⏸️ 승인 대기" if st.session_state.pending else "✅ 대기 없음")

col_chat, col_db = st.columns([1.2, 1])
with col_chat:
    st.subheader("💬 SSE 분석 대화 & 쿠폰 HITL 승인 카드")
    for role, text in st.session_state.chat:
        st.chat_message(role).markdown(text)

    if st.session_state.pending:
        req = st.session_state.pending["hitl_request"]["action_requests"][0]
        with st.container(border=True):
            st.warning(f"⏸️ 쿠폰 발급 관리자 승인 대기 — 도구: `{req['name']}`")
            st.json(req["args"])
            b1, b2 = st.columns(2)
            if b1.button("✅ 쿠폰 발급 허용 (Approve)", key="btn_approve", type="primary", width="stretch"):
                submit_hitl({"type": "approve"})
                st.rerun()
            if b2.button("❌ 쿠폰 발급 거절 (Reject)", key="btn_reject", width="stretch"):
                submit_hitl({"type": "reject", "message": "VIP 쿠폰 발급 기준 재검토 필요 — 반려"})
                st.rerun()

with col_db:
    st.subheader("🗄️ 실시간 `issued_coupons` DB 원장 (`promo_coupons`)")
    if st.session_state.issued_coupons:
        st.success(f"실제 SQLite 원장에 {len(st.session_state.issued_coupons)}건의 쿠폰이 커밋되었습니다.")
        st.dataframe(st.session_state.issued_coupons, width="stretch")
    else:
        if st.session_state.rejected_count > 0:
            st.info("🛡️ 쿠폰 발급 거절(Reject) 처리 완료 — DB 원장 0건이 안전하게 보호되었습니다.")
        else:
            st.info("아직 발급된 쿠폰이 없습니다 (`issued_coupons = 0건`).")

    with st.expander("📡 최근 SSE 프레임 로그", expanded=False):
        st.json(st.session_state.last_events)

prompt = st.chat_input(
    "매출 Top 조회 또는 SAAS-101 쿠폰 발급을 입력해 보세요",
    disabled=st.session_state.pending is not None,
)
if prompt:
    run_query(prompt)
    st.rerun()
