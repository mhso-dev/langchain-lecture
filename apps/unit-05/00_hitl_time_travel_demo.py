"""Unit 05-07 HITL 데모: interrupt_before 멈춤 → 상태(State) 수정 → 이어서 실행 → 타임 트래블 (LLM·API 키 불필요)

실행:  uv run streamlit run apps/unit-05/00_hitl_time_travel_demo.py
노트북 05-07 '5-0 워밍업'의 공지 발송 그래프(draft_notice → send_notice)를 버튼으로 조작합니다.
"""

from typing import TypedDict

import streamlit as st
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph


class NoticeState(TypedDict):
    draft: str  # 단톡방 공지 초안
    sent: bool  # 발송 여부


def draft_notice(state: NoticeState) -> dict:
    return {"draft": "[공지] 토요일 11:30 성수동 브런치 키친 4명 예약 — 예약금 1인 10,000원"}


def send_notice(state: NoticeState) -> dict:
    return {"sent": True}  # 실제 서비스라면 여기서 메시지가 발송됩니다


@st.cache_resource  # 새로고침(rerun)해도 그래프와 체크포인터(메모리)를 그대로 유지합니다
def build_app():
    builder = StateGraph(NoticeState)
    builder.add_node("draft_notice", draft_notice)
    builder.add_node("send_notice", send_notice)
    builder.add_edge(START, "draft_notice")
    builder.add_edge("draft_notice", "send_notice")
    builder.add_edge("send_notice", END)
    return builder.compile(checkpointer=InMemorySaver(), interrupt_before=["send_notice"])  # 발송 직전에 멈춤


app = build_app()
st.set_page_config(page_title="05-07 HITL 데모", page_icon="⏸️", layout="wide")
st.title("⏸️ LangGraph 정적 HITL · 타임 트래블 데모")
st.caption("draft_notice → [⏸️ 멈춤] → send_notice · 노트북 05-07 '5-0 워밍업'과 같은 그래프입니다 (LLM 호출 0회)")

if "run_no" not in st.session_state:
    st.session_state.run_no = 1
thread_id = f"demo-thread-{st.session_state.run_no}"
config = {"configurable": {"thread_id": thread_id}}
snapshot = app.get_state(config)

col_btn, col_state = st.columns([1, 1])
with col_btn:
    st.subheader("1) 버튼으로 조작하기")
    if st.button("⏸️ 실행 후 멈춤 확인", width="stretch"):
        app.invoke({"draft": "", "sent": False}, config)  # draft_notice 실행 후 send_notice 직전에 멈춤
        st.rerun()

    new_draft = st.text_area("✏️ 고칠 공지 문구", value=snapshot.values.get("draft", ""), height=80)
    if st.button("✏️ 상태(State) 수정", width="stretch", disabled=not snapshot.next):
        app.update_state(config, {"draft": new_draft})  # 사람이 초안을 고쳐 체크포인트에 기록
        st.rerun()

    if st.button("▶️ 이어서 실행 (Resume)", width="stretch", disabled=not snapshot.next):
        app.invoke(None, config)  # 입력 None = 멈춘 곳부터 이어서 실행
        st.rerun()

    if st.button("🔄 새 스레드로 처음부터", width="stretch"):
        st.session_state.run_no += 1
        st.rerun()

with col_state:
    st.subheader("2) 현재 상태 스냅샷 (get_state)")
    st.write(f"**thread_id**: `{thread_id}`")
    if not snapshot.values:
        st.info("아직 실행 전입니다. [⏸️ 실행 후 멈춤 확인]을 눌러 보세요.")
    elif snapshot.next:
        st.warning(f"⏸️ 멈춤 — 다음 대기 노드(next) = `{snapshot.next}` · 발송 전 초안을 확인·수정하세요.")
    else:
        st.success("✅ 완료 — next = `()` · 공지가 발송되었습니다.")
    st.json(snapshot.values or {})

st.divider()
st.subheader("3) ⏪ 타임 트래블: 체크포인트 이력 (get_state_history · 최신 → 과거)")
history = list(app.get_state_history(config))
if not history:
    st.caption("체크포인트가 아직 없습니다.")
for i, past in enumerate(history):
    step = past.metadata.get("step")
    c1, c2 = st.columns([4, 1])
    c1.write(f"`[{i}] step={step}` · next=`{past.next}` · draft=`{past.values.get('draft', '')[:40]}` · sent=`{past.values.get('sent')}`")
    if past.next and c2.button("⏪ 여기서 다시 실행", key=f"replay-{i}"):
        app.invoke(None, past.config)  # 과거 checkpoint_id부터 재실행 → 새 분기 체크포인트가 생깁니다
        st.rerun()
