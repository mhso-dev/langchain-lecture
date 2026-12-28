"""MP-13 · B2B SaaS Text-to-SQL & 쿠폰 HITL 버튼형 Streamlit 콘솔 (인프로세스 ASGITransport 구동)

실행: uv run streamlit run apps/mini-projects/mp13_sales_hitl_console_app.py
- 별도 uvicorn 서버를 띄우지 않아도 `apps/mini-projects/mp13_sales_sse_api.py`의 FastAPI 앱을
  `httpx.ASGITransport`로 인프로세스 호출하여 SSE 스트리밍 + HITL 허용/반려 + SQLite 쿠폰 원장을 실시간 체험합니다.
- .env의 OPENAI_API_KEY로 gpt-6-luna를 호출합니다.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

import httpx
import streamlit as st

from langchain_lecture import load_course_env

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import mp13_sales_sse_api as api_mod  # noqa: E402

load_course_env()
st.set_page_config(page_title="MP-13 B2B SaaS HITL 콘솔", page_icon="🎟️", layout="wide")



if not os.getenv("OPENAI_API_KEY", "").strip():
    st.error("저장소 루트의 .env에 OPENAI_API_KEY를 지정한 뒤 앱을 다시 실행하세요.")
    st.stop()


def _run_async(coro):
    """승인 대기와 재개 사이에도 모델 클라이언트의 이벤트 루프를 유지합니다."""
    return st.session_state.runner.run(coro)


def init_inprocess_backend() -> dict:
    """세션 전용 임시 SQLite DB와 MP-13 에이전트 컨텍스트를 초기화합니다."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="mp13_console_"))
    db_path = tmp_dir / "saas_analytics.sqlite3"
    seed_counts = api_mod.seed_saas_analytics_db(db_path)
    agent = api_mod.build_saas_copilot_agent(db_path)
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
    user_id = st.text_input("X-User-Id (실습용 사용자 ID)", value="sales_mgr_hana")
    st.caption("매출 조회와 쿠폰 발급 요청은 gpt-6-luna를 호출합니다.")
    st.divider()
    st.subheader("🎯 원클릭 프리셋 질문")
    st.caption("매출 조회에는 승인 카드가 뜨지 않습니다. SAAS-101의 20% 쿠폰을 승인한 뒤 새 세션에서 같은 요청을 반려해 발급 건수를 비교하세요.")
    btn_read = st.button("📊 읽기 전용 매출 Top 조회 — 즉시 통과", key="btn_preset_read", width="stretch")
    btn_coupon = st.button("🎟️ 고액 VIP 할인 쿠폰 발급 — HITL 승인 대기", key="btn_preset_coupon", width="stretch")
    btn_reset = st.button("🔄 새 세션 초기화", key="btn_reset", width="stretch")

if btn_reset or "backend_ctx" not in st.session_state:
    if "runner" in st.session_state:
        st.session_state.runner.close()
    st.session_state.runner = asyncio.Runner()
    st.session_state.backend_ctx = init_inprocess_backend()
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
    "읽기 전용 SQL은 즉시 통과하고, 고액 VIP 쿠폰 발급은 허용 버튼을 눌러야 DB 원장에 반영됩니다."
)

# ── 상단 메트릭 ──
m1, m2, m3, m4 = st.columns(4)
m1.metric("구동 방식", "인프로세스 ASGI · gpt-6-luna")
m2.metric("발급 쿠폰 원장 (issued_coupons)", len(st.session_state.issued_coupons))
m3.metric("반려 건수", st.session_state.rejected_count)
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
            if b2.button("❌ 쿠폰 발급 반려 (Reject)", key="btn_reject", width="stretch"):
                submit_hitl({"type": "reject", "message": "VIP 쿠폰 발급 기준 재검토 필요 — 반려"})
                st.rerun()

with col_db:
    st.subheader("🗄️ 실시간 `issued_coupons` DB 원장 (`promo_coupons`)")
    if st.session_state.issued_coupons:
        st.success(f"실제 SQLite 원장에 {len(st.session_state.issued_coupons)}건의 쿠폰이 커밋되었습니다.")
        st.dataframe(st.session_state.issued_coupons, width="stretch")
    else:
        if st.session_state.rejected_count > 0:
            st.info("🛡️ 쿠폰 발급 반려(Reject) 처리 완료 — DB 원장 0건이 안전하게 보호되었습니다.")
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
