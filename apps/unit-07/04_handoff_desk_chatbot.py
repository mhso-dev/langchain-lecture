"""Unit 07-12c 실습 앱: 핸드오프 상담 데스크 챗봇 + 핑퐁 상한 방어 비교 콘솔 (DB 없음)

실행: uv run streamlit run apps/unit-07/04_handoff_desk_chatbot.py
- 원클릭 시나리오 프리셋 버튼: [📦 정상 주문→환불 데스크 핸드오프] vs [🛡️ 담당 밖 요청 핑퐁 상한 방어]를 즉시 비교
- 규칙형 가짜 모델(RuleChatModel)로 API 비용 $0, 채팅 입력창은 OPENAI_API_KEY가 있으면 실제 gpt-6-luna로 전환
두 모델이 같은 체크포인터·thread_id를 쓰므로 "지금 담당 데스크(active_agent)"와 핸드오프 횟수가 그대로 이어집니다.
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
os.environ["LANGSMITH_TRACING"] = "false"  # 수업 중 추적 한도 소진·경고 로그 방지

MAX_HANDOFFS = 2
ORDERS = {
    "ORD-2026-1001": {"item": "콜드브루 커피세트", "status": "배송완료", "paid_by": "TossPay 카드", "amount_krw": 32000},
    "ORD-2026-1002": {"item": "유기농 샐러드 박스", "status": "배송중(내일 오전 7시 전 도착)", "paid_by": "TossPay 계좌", "amount_krw": 18900},
}
LABELS = {"order_desk": "🛒 일반 주문 데스크", "refund_desk": "💳 환불·결제 전문 데스크"}
PRESETS = [
    "주문 ORD-2026-1002 지금 어디쯤 오고 있나요?",
    "어제 받은 ORD-2026-1001 커피세트가 깨져서 왔어요. 환불받고 싶어요.",
    "TossPay 카드로 결제했는데 환불금은 언제 들어와요?",
]
SCENARIO_NORMAL = "어제 받은 ORD-2026-1001 커피세트가 깨져서 왔어요. 환불받고 싶어요."
SCENARIO_PINGPONG = "법인카드 한도 증액과 세금계산서 발행을 바로 처리해 주세요."


class HandoffState(AgentState):
    active_agent: NotRequired[str]
    handoff_count: NotRequired[int]
    guard_triggered: NotRequired[bool]


@tool
def get_order_status(order_id: str) -> str:
    """주문번호로 상품명·배송 상태를 조회합니다."""
    row = ORDERS.get(order_id)
    return f"{order_id} · {row['item']} · {row['status']}" if row else f"{order_id}: 없는 주문번호입니다."


@tool
def check_refund_eligibility(order_id: str, reason: str) -> str:
    """파손·변질 등 사유로 환불 가능 여부와 금액을 확인합니다."""
    row = ORDERS.get(order_id)
    if row is None:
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
        next_count = int(runtime.state.get("handoff_count", 0)) + 1
        capped = next_count >= MAX_HANDOFFS
        note = f"[핸드오프 #{next_count}/{MAX_HANDOFFS}] 지금부터 {LABELS[target]}가 고객을 직접 응대합니다. 사유: {reason}"
        if capped:
            note += " (⚠️ 핑퐁 상한 도달 — 추가 이관 금지)"
        msg = ToolMessage(content=note, tool_call_id=runtime.tool_call_id, name=f"transfer_to_{target}")
        return Command(
            update={
                "active_agent": target,
                "handoff_count": next_count,
                "guard_triggered": capped,
                "messages": [msg],
            }
        )

    return transfer


to_refund = make_transfer_tool("refund_desk", "환불·결제·파손 요청을 환불·결제 전문 데스크로 넘깁니다.")
to_order = make_transfer_tool("order_desk", "환불과 무관한 주문·배송 문의를 일반 주문 데스크로 되돌립니다.")
DESKS = {
    "order_desk": (
        "너는 프레시마켓 일반 주문 데스크다. 주문·배송만 직접 답한다. 환불·결제·파손은 직접 답하지 말고 반드시 넘긴다.",
        [get_order_status, to_refund],
    ),
    "refund_desk": (
        "너는 프레시마켓 환불·결제 전문 데스크다. 대화 끝이 [핸드오프] 결과라면 연결 안내로 끝내지 말고 직전 고객 요청을 "
        "도구로 바로 확인해 2문장 이내로 답한다. 주문·배송 문의는 되돌린다.",
        [check_refund_eligibility, get_refund_eta, to_order],
    ),
}


@wrap_model_call(state_schema=HandoffState)
def desk_router(request, handler):
    prompt, tools = DESKS[request.state.get("active_agent", "order_desk")]
    handoff_count = int(request.state.get("handoff_count", 0))
    if handoff_count >= MAX_HANDOFFS:
        # 핑퐁 상한 방어: 추가 transfer 도구를 구조적으로 제거하여 무한 루프 차단
        tools = [t for t in tools if not t.name.startswith("transfer_to_")]
        prompt = (
            prompt
            + f" [PINGPONG_GUARD_ACTIVE: 핸드오프 상한({MAX_HANDOFFS}회)에 도달했습니다. "
            "더 이상 다른 데스크로 넘기지 말고 담당 밖 요청임을 알리며 전담 운영팀 티켓으로 안전 보류 안내하세요.]"
        )
    return handler(request.override(system_prompt=prompt, tools=tools))


def offline_reply(messages):
    """규칙형 $0 응답: 시스템 프롬프트로 현재 데스크·핑퐁 가드 상태를 읽고 다음 행동을 결정합니다."""
    sys_text = str(messages[0].content)
    refund_desk = "환불·결제 전문" in sys_text
    guard_active = "PINGPONG_GUARD_ACTIVE" in sys_text
    last = messages[-1]
    asked = [str(m.content) for m in messages if isinstance(m, HumanMessage)]
    ids = [x for q in asked for x in re.findall(r"ORD-\d{4}-\d{4}", q)]
    order_id, question = (ids[-1] if ids else "ORD-2026-1001"), asked[-1]
    out_of_scope = bool(re.search(r"법인카드|세금계산서|담당 밖|인사|채용|한도 증액", question))

    if guard_active and out_of_scope:
        return (
            f"🛡️ [핑퐁 상한 방어 발동] 데스크 간 이관이 상한({MAX_HANDOFFS}회)에 도달해 자동 핸드오프를 차단했습니다. "
            "법인카드·세금계산서 요청은 주문/환불 데스크 범위 밖이므로 전담 재무·운영팀 티켓으로 안전 보류합니다."
        )

    if out_of_scope:
        if not refund_desk:
            return ("transfer_to_refund_desk", {"reason": "법인카드·정산 키워드 확인 요청"})
        return ("transfer_to_order_desk", {"reason": "환불 대상 아님 — 주문 데스크 재확인 요청"})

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


def build_agents():
    saver = InMemorySaver()
    tools = [get_order_status, check_refund_eligibility, get_refund_eta, to_refund, to_order]
    build = lambda model: create_agent(model, tools=tools, middleware=[desk_router], checkpointer=saver)
    live = None
    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI

        live = build(ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0, use_responses_api=False))
    return build(RuleChatModel(rules=[(lambda msgs: True, offline_reply)])), live


def reset_session() -> None:
    st.session_state.update(
        thread_id=f"desk-{uuid.uuid4().hex[:8]}",
        log=[],
        handoffs=[],
        handoff_count=0,
        guard_triggered=False,
        last_scenario="대기",
    )


def run_turn(text: str, offline: bool, scenario_label: str = "직접 입력") -> None:
    offline_agent, live_agent = st.session_state.agents
    agent = offline_agent if offline or live_agent is None else live_agent
    cfg = {"configurable": {"thread_id": st.session_state.thread_id}, "recursion_limit": 12}
    before = agent.get_state(cfg).values.get("active_agent", "order_desk")
    prev_len = len(agent.get_state(cfg).values.get("messages", []))
    result = agent.invoke({"messages": [{"role": "user", "content": text}]}, cfg)
    after = result.get("active_agent", "order_desk")
    new_msgs = result["messages"][prev_len:]
    cur_desk = before
    for msg in new_msgs:
        if isinstance(msg, ToolMessage) and msg.name and msg.name.startswith("transfer_to_"):
            nxt = msg.name.replace("transfer_to_", "")
            st.session_state.handoffs.append(f"{LABELS[cur_desk]} → {LABELS[nxt]}")
            cur_desk = nxt
    st.session_state.handoff_count = int(result.get("handoff_count", len(st.session_state.handoffs)))
    st.session_state.guard_triggered = bool(result.get("guard_triggered", False))
    st.session_state.last_scenario = scenario_label
    st.session_state.log += [("user", text, ""), ("assistant", result["messages"][-1].content, after)]
    if after != before:
        st.toast(f"{LABELS[after]}로 연결되었습니다")


st.set_page_config(page_title="핸드오프 상담 데스크", page_icon="🔄", layout="wide")

if "agents" not in st.session_state:
    st.session_state.agents = build_agents()

with st.sidebar:
    st.header("🎛️ 상담 제어 · 프리셋")
    reset_clicked = st.button("🔄 새 상담 초기화", key="reset", width="stretch")
    st.divider()
    st.subheader("🧪 단계별 턴 프리셋 ($0)")
    turn_preset_clicked = None
    for i, preset in enumerate(PRESETS):
        if st.button(f"턴 {i + 1} 프리셋 ($0)", key=f"preset_{i}", help=preset, width="stretch"):
            turn_preset_clicked = preset

if reset_clicked or "thread_id" not in st.session_state:
    reset_session()

st.title("🔄 프레시마켓 핸드오프 상담 데스크 · 핑퐁 방어 비교")
st.caption(
    "담당 데스크가 바뀌면 다음 턴에도 바뀐 상담원이 직접 응대하고(active_agent + 체크포인터), "
    f"담당 밖 요청이 왕복하면 상한({MAX_HANDOFFS}회)에서 이관 도구를 제거해 안전 보류합니다."
)

# ── 상단 원클릭 2분기 비교 버튼 ──
c_norm, c_guard, c_reset = st.columns([1.4, 1.4, 0.9])
if c_norm.button("📦 정상 주문→환불 데스크 핸드오프", key="btn_scenario_handoff", type="primary", width="stretch"):
    reset_session()
    run_turn(SCENARIO_NORMAL, offline=True, scenario_label="정상 핸드오프")
    st.rerun()

if c_guard.button("🛡️ 담당 밖 요청 핑퐁 상한 방어", key="btn_scenario_pingpong", width="stretch"):
    reset_session()
    run_turn(SCENARIO_PINGPONG, offline=True, scenario_label="핑퐁 상한 방어")
    st.rerun()

if c_reset.button("🔄 새 상담 초기화", key="btn_top_reset", width="stretch"):
    reset_session()
    st.rerun()

if turn_preset_clicked:
    run_turn(turn_preset_clicked, offline=True, scenario_label="턴 프리셋")
    st.rerun()

if prompt := st.chat_input("문의를 입력하세요 (API 키가 있으면 실제 gpt-6-luna)"):
    run_turn(prompt, offline=False, scenario_label="채팅 입력")
    st.rerun()

offline_agent, _ = st.session_state.agents
desk = offline_agent.get_state({"configurable": {"thread_id": st.session_state.thread_id}}).values.get(
    "active_agent", "order_desk"
)

# ── 상태 요약 메트릭 ──
m1, m2, m3 = st.columns(3)
m1.metric("현재 담당 데스크", LABELS[desk])
m2.metric("핸드오프 횟수 / 상한", f"{st.session_state.handoff_count} / {MAX_HANDOFFS}")
m3.metric("방어 상태", "🛡️ 핑퐁 상한 차단 · 안전 보류" if st.session_state.guard_triggered else "✅ 정상 범위 처리")

st.sidebar.divider()
st.sidebar.markdown(f"### 현재 담당: {LABELS[desk]}")
history = [f"{n}. {h}" for n, h in enumerate(st.session_state.handoffs, 1)] or ["아직 없음"]
st.sidebar.markdown("**핸드오프 기록**\n\n" + "\n".join(history))

for role, text, answered_by in st.session_state.log:
    with st.chat_message(role):
        st.markdown(f"**{LABELS[answered_by]}** · {text}" if answered_by else text)
