"""Unit 07-13b · 버튼으로 승인·수정·반려하는 HITL 챗봇 (DB 없음 · InMemorySaver)

실행:  uv run streamlit run apps/unit-07/02_hitl_approval_chatbot.py

07-13에서 print()로 확인한 결정 중 세 가지를 제공된 버튼으로 실행하고 원장 변화를 확인합니다.
  ✅ 승인(approve) · ✏️ 인자 수정 후 승인(edit) · ❌ 반려 및 재지시(reject)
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
os.environ["LANGSMITH_TRACING"] = "false"  # 노트북과 같이 추적은 끕니다
st.set_page_config(page_title="동아리 총무 HITL 챗봇", page_icon="🙋")

# ── 1) 화면이 다시 그려져도(rerun) 지워지면 안 되는 값은 전부 st.session_state에 둡니다 ──
if "thread_id" not in st.session_state:
    st.session_state.thread_id = f"club-{uuid.uuid4().hex[:8]}"  # 대화 1개 = thread_id 1개
    st.session_state.chat = []        # 화면에 보여 줄 대화 [(역할, 내용)]
    st.session_state.pending = None   # 승인 대기 중인 요청서(HITLRequest) 또는 None
    st.session_state.club = {"notices": [], "orders": []}  # 게시된 공지 · 확정된 발주
# 도구는 별도 스레드에서 실행되어 st.session_state를 못 읽으므로, 같은 dict를 CLUB 이름으로 넘깁니다.
CLUB = st.session_state.club


# ── 2) 도구 3종: 조회는 바로, 공지는 승인, 5만 원 초과 발주는 승인 ──
@tool
def get_club_budget_and_rules() -> str:
    """동아리 남은 예산과 공동구매·공지 규칙을 조회합니다 (부작용 없는 조회)."""
    spent = sum(o["amount_krw"] for o in CLUB["orders"])
    return f"남은 예산 {200000 - spent:,}원 | 5만 원 초과 발주는 총무 승인 | 공지는 게시 전 검토"


@tool
def write_club_notice(title: str, body: str) -> str:
    """동아리 게시판에 공지를 게시합니다 (회원 전체에게 보이는 변경)."""
    CLUB["notices"].append({"title": title, "body": body})
    return f"공지 게시 완료 · 원장 기록 → 제목: {title} | 본문: {body}"  # 실제 기록값을 모델에 돌려줍니다


@tool
def place_group_order(item_name: str, amount_krw: int) -> str:
    """간식·기념품 공동구매를 발주합니다 (공금이 나가는 변경)."""
    CLUB["orders"].append({"item": item_name, "amount_krw": amount_krw})
    return f"발주 완료: {item_name} ({amount_krw:,}원)"


# ── 3) 에이전트는 한 번만 만들어 session_state에 보관합니다 (InMemorySaver가 대화를 기억) ──
if "agent" not in st.session_state:
    st.session_state.agent = create_agent(
        model=init_chat_model("openai:gpt-6-luna", reasoning_effort="none", temperature=0, use_responses_api=False),
        tools=[get_club_budget_and_rules, write_club_notice, place_group_order],
        system_prompt=(
        "당신은 동아리 총무 비서입니다. 발주 요청에는 place_group_order를, 공지 요청에는 write_club_notice를 바로 호출하세요"
        "(승인 절차는 시스템이 처리합니다). 도구는 한 번에 하나씩 호출하고, 반려되면 사유를 반영해 다시 제안하세요. "
        "도구 실행 뒤에는 처음 제안한 값이 아니라 도구 결과에 적힌 실제 기록값(제목·본문·금액)을 그대로 인용해 안내하세요."
    ),
        middleware=[HumanInTheLoopMiddleware(interrupt_on={
            "get_club_budget_and_rules": False,  # 조회: 즉시 실행
            "write_club_notice": {"allowed_decisions": ["approve", "edit", "reject"]},  # 공지: 3버튼
            "place_group_order": InterruptOnConfig(
                allowed_decisions=["approve", "reject"],  # 돈: edit 금지
                when=lambda req: req.tool_call["args"]["amount_krw"] > 50000,
            ),
        })],
        checkpointer=InMemorySaver(),
    )
config = {"configurable": {"thread_id": st.session_state.thread_id}}


def run_agent(payload) -> None:
    """에이전트를 호출하고, 멈췄으면 요청서를 보관 · 끝났으면 답변을 대화에 추가합니다."""
    result = st.session_state.agent.invoke(payload, config=config)
    if "__interrupt__" in result:
        st.session_state.pending = result["__interrupt__"][0].value
    else:
        st.session_state.pending = None
        st.session_state.chat.append(("assistant", result["messages"][-1].content))


def resume(decision: dict, label: str) -> None:
    """버튼 클릭 → 결정 기록 → Command(resume=...)로 재개 → 화면 다시 그리기."""
    pending = st.session_state.pending
    if not pending or len(pending["action_requests"]) != 1:
        return
    if decision["type"] not in pending["review_configs"][0]["allowed_decisions"]:
        return
    st.session_state.chat.append(("user", f"🧑‍⚖️ 총무 결정: {label}"))
    run_agent(Command(resume={"decisions": [decision]}))
    st.rerun()


# ── 4) 사이드바: thread_id · 새 대화 · 예시 질문 · 장부 ──
with st.sidebar:
    st.caption(f"thread_id: `{st.session_state.thread_id}`")
    if st.button("🔄 새 대화 시작"):
        st.session_state.clear()  # 새 thread_id와 새 에이전트로 처음부터
        st.rerun()
    st.subheader("예시 질문")
    for example in ["남은 예산과 규칙 알려 줘", "다음 주 MT 공지 써 줘", "간식 3만 원어치 주문해 줘", "단체 티셔츠 12만 원 발주해 줘"]:
        if st.button(example):
            st.session_state.queued = example
    st.subheader("📋 게시된 공지")
    st.write(CLUB["notices"] or "없음")
    st.subheader("🧾 확정된 발주")
    st.write(CLUB["orders"] or "없음")

# ── 5) 본문: 대화 기록 ──
st.title("🙋 동아리 총무 HITL 챗봇")
for role, text in st.session_state.chat:
    st.chat_message(role).write(text)

# ── 6) 승인 카드: 멈춘 요청이 있을 때만 그립니다 ──
pending = st.session_state.pending
if pending and len(pending["action_requests"]) != 1:
    st.warning("복수 요청은 검토 대기 중입니다. 새 대화에서 한 건씩 요청하세요.")
    for action, review in zip(pending["action_requests"], pending["review_configs"], strict=True):
        st.write(action["name"], action["args"], review["allowed_decisions"])
elif pending:
    action = pending["action_requests"][0]
    allowed = pending["review_configs"][0]["allowed_decisions"]
    with st.container(border=True):
        st.warning(f"⏸️ 승인 대기: `{action['name']}` (허용 결정: {', '.join(allowed)})")
        st.json(action["args"])
        if st.button("✅ 승인 (Approve)", type="primary"):
            resume({"type": "approve"}, "승인")
        if "edit" in allowed:
            with st.expander("✏️ 문구 수정 후 승인 (Edit)"):
                new_args = {k: st.text_area(k, value=str(v)) for k, v in action["args"].items()}
                if st.button("수정한 내용으로 승인"):
                    resume({"type": "edit", "edited_action": {"name": action["name"], "args": new_args}}, "수정 후 승인")
        else:
            st.info("🔒 금전 발주 도구는 수동 Edit가 금지되어 승인/반려만 표시됩니다")
        reason = st.text_input("반려 사유 입력 (예: 예산을 45,000원 이하 간식으로 낮춰 주세요)")
        if st.button("❌ 반려 및 재지시 (Reject)") and reason:
            resume({"type": "reject", "message": reason}, f"반려 — {reason}")

# ── 7) 입력창: 승인 대기 중에는 잠급니다 ──
prompt = st.chat_input("총무 비서에게 부탁해 보세요", disabled=pending is not None)
prompt = prompt or st.session_state.pop("queued", None)
if prompt and pending is None:
    st.session_state.chat.append(("user", prompt))
    with st.spinner("에이전트가 생각 중..."):
        run_agent({"messages": [{"role": "user", "content": prompt}]})
    st.rerun()
