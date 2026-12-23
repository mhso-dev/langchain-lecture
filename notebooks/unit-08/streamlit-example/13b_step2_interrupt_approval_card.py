"""Unit 10-13b Step 2 · HITL 중단(interrupts) 감지 & 승인/반려 카드

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-10/streamlit-example/13b_step2_interrupt_approval_card.py

DB 컨테이너 없이 InMemorySaver 체크포인터와 에이전트를 st.session_state.agent에 1회만 생성하고,
도구 호출이 멈추면(interrupts) 노란 승인 카드를 띄워 ✅ 승인 / ❌ 반려 버튼으로 Command(resume=...)를 보냅니다.
"""

import os
import uuid

import streamlit as st
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, InterruptOnConfig
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from langchain_lecture import load_course_env

load_course_env()
os.environ["LANGSMITH_TRACING"] = "false"
st.set_page_config(page_title="13b Step 2 · HITL 승인/반려 카드", page_icon="⏸️")

# ── 1) 세션 상태 초기화: thread_id · 대화 기록 · 대기 요청서 · 동아리 원장 ──
if "thread_id" not in st.session_state:
    st.session_state.thread_id = f"club-{uuid.uuid4().hex[:8]}"
    st.session_state.chat = []
    st.session_state.pending = None
    st.session_state.club = {"notices": [], "orders": []}
# 도구는 별도 워커 스레드에서 실행되므로 st.session_state 대신 같은 dict 참조(CLUB)를 넘깁니다.
CLUB = st.session_state.club


# ── 2) 동아리 총무 도구 3종 ──
@tool
def get_club_budget_and_rules() -> str:
    """동아리 남은 예산과 공동구매·공지 규칙을 조회합니다 (부작용 없는 조회)."""
    spent = sum(o["amount_krw"] for o in CLUB["orders"])
    return f"남은 예산 {200000 - spent:,}원 | 5만 원 초과 발주는 총무 승인 | 공지는 게시 전 검토"


@tool
def write_club_notice(title: str, body: str) -> str:
    """동아리 게시판에 공지를 게시합니다 (회원 전체에게 보이는 변경)."""
    CLUB["notices"].append({"title": title, "body": body})
    return f"공지 게시 완료 · 원장 기록 → 제목: {title} | 본문: {body}"


@tool
def place_group_order(item_name: str, amount_krw: int) -> str:
    """간식·기념품 공동구매를 발주합니다 (공금이 나가는 변경)."""
    CLUB["orders"].append({"item": item_name, "amount_krw": amount_krw})
    return f"발주 완료: {item_name} ({amount_krw:,}원)"


# ── 3) 에이전트는 최초 1회만 생성해 session_state에 보관 (Step 2: 승인/반려 2버튼 기본 골격) ──
if "agent" not in st.session_state:
    st.session_state.agent = create_agent(
        model=init_chat_model("openai:gpt-6-luna", reasoning_effort="none", temperature=0, use_responses_api=False),
        tools=[get_club_budget_and_rules, write_club_notice, place_group_order],
        system_prompt=(
            "당신은 동아리 총무 비서입니다. 발주 요청에는 place_group_order를, 공지 요청에는 write_club_notice를 바로 호출하세요"
            "(승인 절차는 시스템이 처리합니다). 도구는 한 번에 하나씩 호출하고, 반려되면 사유를 반영해 다시 제안하세요."
        ),
        middleware=[HumanInTheLoopMiddleware(interrupt_on={
            "get_club_budget_and_rules": False,
            "write_club_notice": {"allowed_decisions": ["approve", "reject"]},
            "place_group_order": InterruptOnConfig(
                allowed_decisions=["approve", "reject"],
                when=lambda req: req.tool_call["args"]["amount_krw"] > 50000,
            ),
        })],
        checkpointer=InMemorySaver(),
    )
config = {"configurable": {"thread_id": st.session_state.thread_id}}


def run_agent(payload) -> None:
    """에이전트를 호출하고, 체크포인터 interrupts가 있으면 대기 카드를 저장합니다."""
    result = st.session_state.agent.invoke(payload, config=config)
    interrupts = st.session_state.agent.get_state(config).interrupts
    if interrupts:
        st.session_state.pending = interrupts[0].value
    else:
        st.session_state.pending = None
        st.session_state.chat.append(("assistant", result["messages"][-1].content))


def resume(decision: dict, label: str) -> None:
    """승인/반려 버튼 클릭 → Command(resume={"decisions": [...]}) 재개 → st.rerun()."""
    st.session_state.chat.append(("user", f"🧑‍⚖️ 총무 결정: {label}"))
    run_agent(Command(resume={"decisions": [decision]}))
    st.rerun()


# ── 4) 사이드바: 세션 정보 · 예시 질문 · 실시간 원장 ──
with st.sidebar:
    st.caption(f"thread_id: `{st.session_state.thread_id}`")
    if st.button("🔄 새 대화 시작", key="btn_reset"):
        st.session_state.clear()
        st.rerun()
    st.subheader("예시 질문")
    for idx, ex in enumerate(["남은 예산과 규칙 알려 줘", "간식 3만 원어치 주문해 줘", "단체 티셔츠 12만 원 발주해 줘"]):
        if st.button(ex, key=f"preset_{idx}"):
            st.session_state.queued = ex
    st.subheader("📋 게시된 공지")
    st.write(CLUB["notices"] or "없음")
    st.subheader("🧾 확정된 발주")
    st.write(CLUB["orders"] or "없음")

# ── 5) 본문: 대화 이력 + 노란 승인 대기 카드 + 입력창 잠금 ──
st.title("⏸️ Step 2 · HITL 중단 감지 & 승인/반려 카드")
for role, text in st.session_state.chat:
    st.chat_message(role).write(text)

pending = st.session_state.pending
if pending:
    action = pending["action_requests"][0]
    with st.container(border=True):
        st.warning(f"⏸️ 승인 대기 중: `{action['name']}`")
        st.json(action["args"])
        if st.button("✅ 승인 (Approve)", key="btn_approve", type="primary"):
            resume({"type": "approve"}, "승인")
        reason = st.text_input("반려 사유 입력", placeholder="예: 예산을 45,000원 이하 간식으로 낮춰 주세요", key="reject_reason")
        if st.button("❌ 반려 (Reject)", key="btn_reject") and reason.strip():
            resume({"type": "reject", "message": reason.strip()}, f"반려 — {reason.strip()}")

prompt = st.chat_input("총무 비서에게 부탁해 보세요", disabled=pending is not None)
prompt = prompt or st.session_state.pop("queued", None)
if prompt and pending is None:
    st.session_state.chat.append(("user", prompt))
    with st.spinner("에이전트가 생각 중..."):
        run_agent({"messages": [{"role": "user", "content": prompt}]})
    st.rerun()
