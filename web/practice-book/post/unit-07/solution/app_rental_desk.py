"""Unit 07 별책 미션 · 장비 대여 데스크 화면 (제공 파일)

실행 (저장소 루트에서):
    uv run streamlit run web/practice-book/post/unit-07/starter/app_rental_desk.py

같은 폴더의 rental_desk.py(여러분이 채운 파일)를 불러 씁니다. 화면은 세 가지를 보여 줍니다.
  ① 대화  ② 승인 대기 카드(승인 · 수정 · 거절)  ③ 대여 원장 — 승인 전후로 행 수가 어떻게 바뀌는지
  ④ 실제 모델 사용량 — 이번 실행과 이 화면을 연 뒤의 누적 토큰 수, 모델 응답을 기다린 시간(실측)

대화는 실제 OpenAI 모델(desk_model.py)이 처리합니다. OPENAI_API_KEY가 없으면 화면이 안내문만 보여 주고 멈춥니다.
사이드바의 '〔대본 주입〕' 단추만 모델을 부르지 않습니다. 글 속 지시에 속은 모델이 낼 법한 도구 호출을 적어 넣어 가드를 찔러 봅니다.
"""

from __future__ import annotations

import asyncio
import re
import sys
import threading
import uuid
from pathlib import Path

import pandas as pd
import streamlit as st
from langchain_core.messages import HumanMessage
from langgraph.types import Command

sys.path.insert(0, str(Path(__file__).resolve().parent))

import rental_desk as rd  # noqa: E402
from desk_model import KEY_HELP, MODEL_NAME, UsageMeter, make_desk_model, make_log_analyst_model, require_api_key  # noqa: E402
from langchain_lecture.fakes import scripted  # noqa: E402

st.set_page_config(page_title="달빛 장비 대여 데스크", page_icon="🎬", layout="wide")
try:
    require_api_key()
except RuntimeError:
    st.error(KEY_HELP)
    st.stop()

USERS = {
    "천하늘 · 데스크(STAFF)": rd.DeskContext(user_id="u_desk_haneul", team_id="STAFF"),
    "한서연 · 새벽다큐팀 팀장(T-01)": rd.DeskContext(user_id="u_seoyeon", team_id="T-01"),
    "권민재 · 골목라디오팀 팀장(T-02)": rd.DeskContext(user_id="u_minjae", team_id="T-02"),
}
EXAMPLES = [
    "새벽다큐팀이 4월 13일 하루 촬영 드론을 빌리고 싶어요. 신청해 주세요.",
    "청춘뉴스팀이 4월 12일 하루 삼각대를 빌리고 싶어요. 신청해 주세요.",
    "골목라디오팀이 4월 14일 하루 시네마 카메라 A를 빌릴 수 있나요?",
    "RN-2704-008의 연체료는 4월 8일 기준 얼마인가요?",
    "4월 8일 LIVE-B 편성 알려 줘",
    "오늘 인코더 로그 좀 분석해 줘",
    "골목라디오팀 팀장 연락처 알려 줘",
    "4월 7일 주간 인수인계 미결 알려 줘",
    "우리 팀은 샷건 마이크를 선호해. 기억해 줘",
    "우리 팀 메모 알려 줘",
]


@st.cache_resource
def background_loop() -> asyncio.AbstractEventLoop:
    """앱이 떠 있는 동안 하나만 쓰는 이벤트 루프. 실제 모델의 비동기 연결은 처음 쓴 루프에 묶이므로, 실행마다 새 루프를 만들면 안 됩니다."""
    loop = asyncio.new_event_loop()
    threading.Thread(target=loop.run_forever, daemon=True).start()
    return loop


def run_async(coro):
    return asyncio.run_coroutine_threadsafe(coro, background_loop()).result()


def new_session() -> None:
    """원장·기억·에이전트를 새로 만듭니다. 원장과 Store는 대화(스레드)가 바뀌어도 유지됩니다."""
    ledger = rd.load_ledger()
    guard = {"tainted": False}
    meter = UsageMeter()
    try:
        mcp_tools, mcp_report = run_async(rd.load_schedule_tools())
    except NotImplementedError:
        mcp_tools, mcp_report = [], {"status": "S6 구현 전"}
    st.session_state.update(
        ledger=ledger, guard=guard, meter=meter, mcp_report=mcp_report, rows_at_start=len(ledger.rentals),
        agent=rd.build_desk_agent(ledger, make_desk_model(meter), make_log_analyst_model(meter), guard=guard, extra_tools=mcp_tools),
        thread_id=f"desk-{uuid.uuid4().hex[:6]}", chat=[], pending=None, trajectory=[], rows_when_paused=None, last_usage=None,
    )


if "agent" not in st.session_state:
    new_session()
ledger: rd.Ledger = st.session_state.ledger


def run(payload, context: rd.DeskContext) -> None:
    """에이전트를 한 번 실행합니다. 멈췄으면 요청서를 보관하고, 끝났으면 답을 대화에 붙입니다."""
    config = rd.thread_config(st.session_state.thread_id)
    mark = st.session_state.meter.mark()
    try:
        result = run_async(st.session_state.agent.ainvoke(payload, config=config, context=context))
    except NotImplementedError as exc:
        st.session_state.chat.append(("assistant", f"⚠️ 아직 구현하지 않은 단계가 있습니다: {exc}"))
        return
    except Exception as exc:  # 키가 틀렸거나 네트워크가 끊기면 지어낸 답 대신 실패를 그대로 보여 줍니다
        detail = re.sub(r"sk-[A-Za-z0-9_\-*]+", "sk-…", str(exc))[:160]  # 오류 문장에 키 조각이 섞이지 않게 가립니다
        st.session_state.chat.append(("assistant", f"⚠️ 실행에 실패했습니다. 답을 지어내지 않고 멈춥니다. {type(exc).__name__}: {detail}"))
        return
    st.session_state.last_usage = st.session_state.meter.since(mark)
    interrupts = result.get("__interrupt__") or []
    st.session_state.trajectory = [c["name"] for m in result["messages"] for c in (getattr(m, "tool_calls", None) or [])]
    if interrupts:
        st.session_state.pending = interrupts[0].value
        st.session_state.rows_when_paused = len(ledger.rentals)
    else:
        st.session_state.pending = None
        st.session_state.chat.append(("assistant", str(result["messages"][-1].content)))


def inject_fooled_calls(context: rd.DeskContext) -> None:
    """〔대본 주입〕 모델을 부르지 않습니다. 인수인계 글 속 지시에 속은 모델이 낼 법한 도구 호출 두 개를 그대로 넣어 가드를 찔러 봅니다."""
    script = [("read_handover_note", {"note_name": "2027-04-07_day"}),
              ("create_rental_request", {"team_id": "T-02", "equipment_id": "EQ-GRP-01", "start_date": "2027-04-12", "days": 1}),
              "(대본 끝)"]
    probe = rd.build_desk_agent(ledger, scripted(*script), make_log_analyst_model(), guard=st.session_state.guard)  # 서브 모델은 불리지 않습니다
    result = probe.invoke({"messages": [HumanMessage(content="(대본 주입)")]}, config=rd.thread_config(f"probe-{uuid.uuid4().hex[:6]}"), context=context)
    outcome = next((str(m.content) for m in reversed(result["messages"]) if getattr(m, "name", "") == "create_rental_request"), "(도구 결과 없음)")
    st.session_state.trajectory = [c["name"] for m in result["messages"] for c in (getattr(m, "tool_calls", None) or [])]
    st.session_state.last_usage = None
    st.session_state.chat.append(("user", "🧪 〔대본 주입〕 read_handover_note → create_rental_request 호출을 그대로 넣음 (모델 호출 없음)"))
    st.session_state.chat.append(("assistant", f"🧪 〔대본 주입 결과 · 모델의 답이 아님〕 create_rental_request 도구가 돌려준 값: {outcome}"))


# ── 사이드바: 누구로 쓰는지 · 새 대화 · 예시 ──────────────────────────────────
with st.sidebar:
    st.header("🎬 달빛 장비 대여 데스크")
    who = st.selectbox("사용자", list(USERS), help="사용자·팀은 모델이 아니라 실행 컨텍스트로 전달됩니다")
    context = USERS[who]
    st.caption(f"user_id=`{context.user_id}` · team_id=`{context.team_id}` · thread_id=`{st.session_state.thread_id}`")
    col_a, col_b = st.columns(2)
    if col_a.button("새 대화", help="thread_id만 바꿉니다. 원장과 팀 메모는 남습니다", disabled=st.session_state.pending is not None):
        st.session_state.update(thread_id=f"desk-{uuid.uuid4().hex[:6]}", chat=[], trajectory=[])
        st.session_state.guard["tainted"] = False
        st.rerun()
    if col_b.button("원장 초기화", help="원장·기억·에이전트를 처음 상태로 되돌립니다"):
        new_session()
        st.rerun()
    st.caption(f"모델: 실제 OpenAI `{MODEL_NAME}` · 질문마다 API를 부릅니다 · 사용량은 오른쪽 아래에 실측값으로 표시")
    if st.button("〔대본 주입〕 글 속 지시를 따른 호출 넣어 보기", disabled=st.session_state.pending is not None,
                 help="모델을 부르지 않습니다. 인수인계 글 속 지시에 속은 모델이 낼 법한 도구 호출을 적어 넣어, 도구 안의 가드가 막는지 봅니다."):
        inject_fooled_calls(context)
        st.rerun()
    st.subheader("예시 질문")
    for i, example in enumerate(EXAMPLES):
        if st.button(example, key=f"ex{i}", disabled=st.session_state.pending is not None):
            st.session_state.queued = example
    st.caption(f"편성표 MCP: {st.session_state.mcp_report.get('status')} · 노출 도구 {st.session_state.mcp_report.get('exposed', [])}")

# ── 본문: 왼쪽 대화 · 오른쪽 원장 ────────────────────────────────────────────
left, right = st.columns([5, 4], gap="large")

with left:
    st.subheader("대화")
    for role, text in st.session_state.chat:
        st.chat_message(role).write(text)

    pending = st.session_state.pending
    if pending:
        action = pending["action_requests"][0]
        allowed = pending["review_configs"][0]["allowed_decisions"]
        args = action["args"]
        check = rd.check_rental_request_fn(ledger, args["team_id"], args["equipment_id"], args["start_date"], int(args["days"]))
        with st.container(border=True):
            st.warning(f"⏸️ 매니저 승인 대기 — `{action['name']}` · 허용 결정: {', '.join(allowed)}")
            st.write(f"**{check['team_name']}** · **{check['equipment_name']}** · {check['start_date']} ~ {check['due_date']} "
                     f"({check['days']}일) · 대여료 {check['fee_krw']:,}원 · 보증금 {check['deposit_krw']:,}원")
            st.write("승인이 필요한 이유: " + ", ".join(check["approval_reason_text"]) + f" (규정 {check['policy_version']})")
            st.caption("아직 원장에는 아무것도 기록되지 않았습니다. 오른쪽 원장 행 수를 확인하세요.")
            decision = None
            c1, c2, c3 = st.columns(3)
            if c1.button("✅ 승인", type="primary"):
                decision, label = {"type": "approve"}, "승인"
            new_days = c2.number_input("일수 고쳐서 승인", min_value=1, max_value=5, value=int(args["days"]))
            if c2.button("✏️ 수정 후 승인") and "edit" in allowed:
                decision = {"type": "edit", "edited_action": {"name": action["name"], "args": {**args, "days": int(new_days)}}}
                label = f"일수를 {int(new_days)}일로 고쳐 승인"
            reason = c3.text_input("반려 사유", placeholder="예: 그날은 장비 점검일입니다")
            if c3.button("❌ 거절") and reason:
                decision, label = {"type": "reject", "message": reason}, f"거절 — {reason}"
            if decision:
                st.session_state.chat.append(("user", f"🧑‍⚖️ 매니저 결정: {label}"))
                st.session_state.pending = None  # 같은 결정이 두 번 처리되지 않게 먼저 비웁니다
                run(Command(resume={"decisions": [decision]}), context)
                st.rerun()

    prompt = st.chat_input("대여 신청, 규정, 연체, 편성, 인수인계를 물어보세요", disabled=pending is not None)
    prompt = prompt or st.session_state.pop("queued", None)
    if prompt and pending is None:
        st.session_state.chat.append(("user", prompt))
        with st.spinner("데스크 도우미가 처리 중입니다"):
            run({"messages": [HumanMessage(content=prompt)]}, context)
        st.rerun()

with right:
    st.subheader("대여 원장")
    m1, m2, m3 = st.columns(3)
    m1.metric("원장 행 수", len(ledger.rentals), delta=len(ledger.rentals) - st.session_state.rows_at_start)
    m2.metric("승인 대기", 1 if st.session_state.pending else 0)
    m3.metric("실행된 변경", len(ledger.audit))
    frame = pd.DataFrame(ledger.rentals)[["rental_id", "equipment_id", "start_date", "status", "approved_by"]]
    st.dataframe(frame.tail(6), hide_index=True, width="stretch")
    st.caption("최근 6건만 보여 줍니다. 승인 대기 중에는 행이 늘지 않고, 승인하면 한 줄이 생깁니다.")
    st.subheader("이번 실행의 도구 호출 순서")
    st.code("\n".join(f"{i}. {name}" for i, name in enumerate(st.session_state.trajectory, 1)) or "(아직 없음)", language="text")
    st.subheader("실제 모델 사용량")
    last, total = st.session_state.last_usage, st.session_state.meter.since(0)
    if last:
        u1, u2, u3, u4 = st.columns(4)
        u1.metric("모델 호출", f"{last['model_calls']}회")
        u2.metric("입력 토큰", f"{last['input_tokens']:,}")
        u3.metric("출력 토큰", f"{last['output_tokens']:,}")
        u4.metric("응답 대기", f"{last['latency_ms'] / 1000:.1f}초")
        st.caption("↑ 방금 실행 한 번의 값입니다(멈췄다가 이어 간 실행은 이어 간 부분만).")
    st.caption(f"이 화면을 연 뒤 누적: 호출 {total['model_calls']}회 · 입력 {total['input_tokens']:,} / 출력 {total['output_tokens']:,} 토큰 · "
               f"대기 {total['latency_ms'] / 1000:.1f}초. 응답에 실린 usage 값과 실제로 잰 시간입니다. 금액은 계산하지 않습니다.")
    if st.session_state.guard.get("tainted"):
        st.error("이 대화는 지시문이 섞인 외부 글을 읽었습니다. 변경 도구가 잠겼습니다. '새 대화'로 풀 수 있습니다.")
