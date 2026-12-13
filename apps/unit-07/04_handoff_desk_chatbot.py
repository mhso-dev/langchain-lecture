"""Unit 07-12c 실습 앱: 핸드오프 상담 데스크 챗봇 (DB 없음)

실행: uv run streamlit run apps/unit-07/04_handoff_desk_chatbot.py
- 사이드바 프리셋 버튼: 규칙형 가짜 모델(RuleChatModel)로 API 비용 $0, 항상 같은 결과
- 채팅 입력창: OPENAI_API_KEY가 있으면 실제 gpt-6-luna, 없으면 같은 가짜 모델로 대체
두 모델이 같은 체크포인터·thread_id를 쓰므로 "지금 담당 데스크(active_agent)"가 모드를 바꿔도 이어집니다.
"""

import os
import re
import uuid
from typing import NotRequired

import streamlit as st
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import wrap_model_call
from langchain.messages import HumanMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from langchain_lecture import load_course_env
from langchain_lecture.fakes import RuleChatModel

load_course_env()
os.environ["LANGSMITH_TRACING"] = "false"  # 수업 중 추적 한도 소진·경고 로그 방지 (필요하면 지우세요)
ORDERS = {
    "ORD-2026-1001": {"item": "콜드브루 커피세트", "status": "배송완료", "paid_by": "TossPay 카드", "amount_krw": 32000},
    "ORD-2026-1002": {"item": "유기농 샐러드 박스", "status": "배송중(내일 오전 7시 전 도착)", "paid_by": "TossPay 계좌", "amount_krw": 18900},
}
LABELS = {"order_desk": "🛒 일반 주문 데스크", "refund_desk": "💳 환불·결제 전문 데스크"}
PRESETS = ["주문 ORD-2026-1002 지금 어디쯤 오고 있나요?",
           "어제 받은 ORD-2026-1001 커피세트가 깨져서 왔어요. 환불받고 싶어요.",
           "TossPay 카드로 결제했는데 환불금은 언제 들어와요?"]


class HandoffState(AgentState):
    active_agent: NotRequired[str]


@tool
def get_order_status(order_id: str) -> str:
    """주문번호로 상품명·배송 상태를 조회합니다."""
    row = ORDERS.get(order_id)
    return f"{order_id} · {row['item']} · {row['status']}" if row else f"{order_id}: 없는 주문번호입니다."


@tool
def check_refund_eligibility(order_id: str, reason: str) -> str:
    """파손·변질 등 사유로 환불 가능 여부와 금액을 확인합니다."""
    row = ORDERS.get(order_id)
    if row is None:  # 없는 주문에 '환불 가능 · 0원'을 돌려주면 안 됩니다.
        return f"{order_id}: 없는 주문번호라 환불 심사를 할 수 없습니다. 주문번호를 다시 확인해 주세요."
    return f"{order_id} 환불 가능: 수령 7일 이내 파손 사진 접수 시 전액 {row['amount_krw']:,}원 환불 (사유: {reason})"


@tool
def get_refund_eta(order_id: str) -> str:
    """결제수단별 환불 입금 예정일을 알려 줍니다."""
    row = ORDERS.get(order_id)
    if row is None:
        return f"{order_id}: 없는 주문번호라 환불 입금 예정일을 안내할 수 없습니다."
    return f"{order_id} 결제수단 {row['paid_by']}: 카드는 영업일 3~5일, 계좌는 접수 즉시 환불됩니다."


def make_transfer_tool(target: str, description: str):
    @tool(f"transfer_to_{target}", description=description)
    def transfer(reason: str, runtime: ToolRuntime) -> Command:
        note = f"[핸드오프] 지금부터 {LABELS[target]}가 고객을 직접 응대합니다. 사유: {reason}"
        msg = ToolMessage(content=note, tool_call_id=runtime.tool_call_id, name=f"transfer_to_{target}")
        return Command(update={"active_agent": target, "messages": [msg]})
    return transfer


to_refund = make_transfer_tool("refund_desk", "환불·결제·파손 요청을 환불·결제 전문 데스크로 넘깁니다.")
to_order = make_transfer_tool("order_desk", "환불과 무관한 주문·배송 문의를 일반 주문 데스크로 되돌립니다.")
DESKS = {
    "order_desk": ("너는 프레시마켓 일반 주문 데스크다. 주문·배송만 직접 답한다. 환불·결제·파손은 직접 답하지 말고 반드시 넘긴다.",
                   [get_order_status, to_refund]),
    "refund_desk": ("너는 프레시마켓 환불·결제 전문 데스크다. 대화 끝이 [핸드오프] 결과라면 연결 안내로 끝내지 말고 직전 고객 요청을 "
                    "도구로 바로 확인해 2문장 이내로 답한다. 주문·배송 문의는 되돌린다.",
                    [check_refund_eligibility, get_refund_eta, to_order]),
}


@wrap_model_call(state_schema=HandoffState)
def desk_router(request, handler):
    prompt, tools = DESKS[request.state.get("active_agent", "order_desk")]
    return handler(request.override(system_prompt=prompt, tools=tools))


def offline_reply(messages):
    """규칙형 $0 응답: 시스템 프롬프트로 지금 데스크를 알고, 마지막 메시지로 다음 행동을 고릅니다."""
    refund_desk, last = "환불·결제 전문" in str(messages[0].content), messages[-1]
    asked = [m.content for m in messages if isinstance(m, HumanMessage)]
    ids = [x for q in asked for x in re.findall(r"ORD-\d{4}-\d{4}", q)]
    order_id, question = (ids[-1] if ids else "ORD-2026-1001"), asked[-1]
    if isinstance(last, ToolMessage):
        if last.name == "transfer_to_refund_desk":
            return ("check_refund_eligibility", {"order_id": order_id, "reason": "상품 파손"})
        if last.name == "transfer_to_order_desk":
            return ("get_order_status", {"order_id": order_id})
        return f"확인 결과를 안내드려요. {last.content}"
    if not refund_desk and re.search("환불|결제|파손|깨져", question):
        return ("transfer_to_refund_desk", {"reason": "환불 요청"})
    if refund_desk and not re.search("환불|결제|파손", question):
        return ("transfer_to_order_desk", {"reason": "배송 문의"})
    if refund_desk and re.search("언제|들어", question):
        return ("get_refund_eta", {"order_id": order_id})
    if refund_desk:
        return ("check_refund_eligibility", {"order_id": order_id, "reason": "상품 파손"})
    return ("get_order_status", {"order_id": order_id})


@st.cache_resource
def build_agents():
    saver, tools = InMemorySaver(), [get_order_status, check_refund_eligibility, get_refund_eta, to_refund, to_order]
    build = lambda model: create_agent(model, tools=tools, middleware=[desk_router], checkpointer=saver)
    live = None
    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        live = build(ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0, use_responses_api=False))
    return build(RuleChatModel(rules=[(lambda msgs: True, offline_reply)])), live


def run_turn(text: str, offline: bool) -> None:
    offline_agent, live_agent = build_agents()
    agent = offline_agent if offline or live_agent is None else live_agent
    cfg = {"configurable": {"thread_id": st.session_state.thread_id}, "recursion_limit": 12}
    before = agent.get_state(cfg).values.get("active_agent", "order_desk")
    result = agent.invoke({"messages": [{"role": "user", "content": text}]}, cfg)
    after = result.get("active_agent", "order_desk")
    st.session_state.log += [("user", text, ""), ("assistant", result["messages"][-1].content, after)]
    if after != before:
        st.session_state.handoffs.append(f"{LABELS[before]} → {LABELS[after]}")
        st.toast(f"{LABELS[after]}로 연결되었습니다")


st.set_page_config(page_title="핸드오프 상담 데스크", page_icon="🔄")
reset_clicked = st.sidebar.button("🔄 대화 초기화", key="reset")
if reset_clicked or "thread_id" not in st.session_state:
    st.session_state.update(thread_id=f"desk-{uuid.uuid4().hex[:8]}", log=[], handoffs=[])

st.title("🔄 프레시마켓 핸드오프 상담 데스크")
st.caption("담당 데스크가 바뀌면 다음 턴에도 바뀐 상담원이 직접 응대합니다 (active_agent + 체크포인터).")
for i, preset in enumerate(PRESETS):
    if st.sidebar.button(f"턴 {i + 1} 프리셋 ($0)", key=f"preset_{i}", help=preset):
        run_turn(preset, offline=True)
if prompt := st.chat_input("문의를 입력하세요 (API 키가 있으면 실제 gpt-6-luna)"):
    run_turn(prompt, offline=False)

offline_agent, _ = build_agents()
desk = offline_agent.get_state({"configurable": {"thread_id": st.session_state.thread_id}}).values.get("active_agent", "order_desk")
st.sidebar.markdown(f"### 현재 담당: {LABELS[desk]}")
history = [f"{n}. {h}" for n, h in enumerate(st.session_state.handoffs, 1)] or ["아직 없음"]
st.sidebar.markdown("**핸드오프 기록**\n\n" + "\n".join(history))
for role, text, answered_by in st.session_state.log:
    with st.chat_message(role):
        st.markdown(f"**{LABELS[answered_by]}** · {text}" if answered_by else text)
