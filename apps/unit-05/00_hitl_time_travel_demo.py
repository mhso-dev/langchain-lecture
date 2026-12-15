"""Unit 05-07 HITL 데모: interrupt_before 멈춤 → 허용(Approve)·수정 허용(Edit)·거절(Reject) → 타임 트래블 (LLM·API 키 불필요)

실행:  uv run streamlit run apps/unit-05/00_hitl_time_travel_demo.py
노트북 05-07 '5-0 워밍업'의 공지 발송 그래프(draft_notice → send_notice)를 3버튼 승인 카드와 실시간 원장으로 조작합니다.
"""

from typing import TypedDict

import streamlit as st
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph


class NoticeState(TypedDict):
    draft: str  # 단톡방 공지 초안
    sent: bool  # 실제 발송 여부
    decision: str  # pending | approved | edited | rejected
    reject_reason: str  # 거절 시 사유


def draft_notice(state: NoticeState) -> dict:
    return {
        "draft": "[공지] 토요일 11:30 성수동 브런치 키친 4명 예약 — 예약금 1인 10,000원",
        "sent": False,
        "decision": "pending",
        "reject_reason": "",
    }


def send_notice(state: NoticeState) -> dict:
    # 실제 서비스라면 이 노드에서 외부 메신저/알림톡 API를 호출합니다.
    return {"sent": True}


def build_app():
    builder = StateGraph(NoticeState)
    builder.add_node("draft_notice", draft_notice)
    builder.add_node("send_notice", send_notice)
    builder.add_edge(START, "draft_notice")
    builder.add_edge("draft_notice", "send_notice")
    builder.add_edge("send_notice", END)
    return builder.compile(
        checkpointer=InMemorySaver(),
        interrupt_before=["send_notice"],  # 발송 직전에 정적 중단
    )


st.set_page_config(page_title="05-07 HITL 3버튼 승인 데모", page_icon="⏸️", layout="wide")
st.title("⏸️ LangGraph 정적 HITL 3버튼 승인 · 타임 트래블 데모")
st.caption(
    "draft_notice → [⏸️ 멈춤] → send_notice · 같은 그래프에서 "
    "원안 허용(Approve) · 초안 수정 후 허용(Edit) · 발송 거절(Reject)을 버튼으로 비교합니다 (LLM 호출 0회)"
)

if "graph_app" not in st.session_state:
    st.session_state.graph_app = build_app()
if "run_no" not in st.session_state:
    st.session_state.run_no = 1
if "sent_ledger" not in st.session_state:
    st.session_state.sent_ledger = []
if "rejected_ledger" not in st.session_state:
    st.session_state.rejected_ledger = []

app = st.session_state.graph_app
thread_id = f"demo-thread-{st.session_state.run_no}"
config = {"configurable": {"thread_id": thread_id}}
snapshot = app.get_state(config)

# ── 상단 실시간 발송 원장 패널 ──
st.subheader("📊 실시간 발송 원장 패널 (허용 vs 거절 차단 효과)")
m1, m2, m3 = st.columns(3)
m1.metric("발송 완료 건수", len(st.session_state.sent_ledger))
m2.metric("거절로 차단된 건수", len(st.session_state.rejected_ledger))
m3.metric("현재 스레드", thread_id)

if len(st.session_state.sent_ledger) == 0 and len(st.session_state.rejected_ledger) > 0:
    st.info("🛡️ 거절(Reject)로 차단 완료 — 실제 발송 원장 0건이 안전하게 보호되었습니다.")
elif len(st.session_state.sent_ledger) > 0:
    st.success(f"📨 승인된 공지 {len(st.session_state.sent_ledger)}건이 발송 원장에 기록되었습니다.")

st.divider()

col_btn, col_state = st.columns([1.15, 1])
with col_btn:
    st.subheader("1) 그래프 실행 및 3버튼 HITL 승인 카드")
    c_start, c_new = st.columns(2)
    if c_start.button("⏸️ 실행 후 멈춤 확인", key="btn_start", width="stretch"):
        app.invoke({"draft": "", "sent": False, "decision": "pending", "reject_reason": ""}, config)
        st.rerun()

    if c_new.button("🔄 새 스레드로 처음부터", key="btn_new_thread", width="stretch"):
        st.session_state.run_no += 1
        st.rerun()

    if snapshot.next:
        with st.container(border=True):
            st.warning(f"⏸️ 승인 대기 중 — 다음 실행 예정 노드: `{snapshot.next}`")
            new_draft = st.text_area(
                "✏️ 수정할 공지 문구 (Edit 시 반영)",
                value=snapshot.values.get("draft", ""),
                height=85,
                key=f"draft_input_{thread_id}",
            )
            reject_reason = st.text_input(
                "거절 사유 (Reject 시 감사 로그에 기록)",
                value="예약금 안내 문구 보류 — 총무 최종 확인 필요",
                key=f"reject_reason_{thread_id}",
            )

            b1, b2, b3 = st.columns(3)
            if b1.button("✅ 원안 허용·발송 (Approve)", key="btn_approve", type="primary", width="stretch"):
                app.update_state(config, {"decision": "approved"})
                final_state = app.invoke(None, config)
                st.session_state.sent_ledger.append(
                    {"thread_id": thread_id, "decision": "approved", "draft": final_state["draft"]}
                )
                st.rerun()

            if b2.button("✏️ 초안 수정 후 허용 (Edit)", key="btn_edit_approve", width="stretch"):
                app.update_state(config, {"draft": new_draft, "decision": "edited"})
                final_state = app.invoke(None, config)
                st.session_state.sent_ledger.append(
                    {"thread_id": thread_id, "decision": "edited", "draft": final_state["draft"]}
                )
                st.rerun()

            if b3.button("❌ 발송 거절·취소 (Reject)", key="btn_reject", width="stretch"):
                # as_node="send_notice"로 send_notice 본문을 실행하지 않고 종료 상태로 전이 → 원장 0건 보호
                app.update_state(
                    config,
                    {"sent": False, "decision": "rejected", "reject_reason": reject_reason},
                    as_node="send_notice",
                )
                st.session_state.rejected_ledger.append(
                    {
                        "thread_id": thread_id,
                        "decision": "rejected",
                        "reason": reject_reason,
                        "blocked_draft": snapshot.values.get("draft", ""),
                    }
                )
                st.rerun()
    else:
        st.caption("승인 카드는 그래프가 `send_notice` 직전에 멈춘 상태(`snapshot.next`)일 때 활성화됩니다.")

with col_state:
    st.subheader("2) 현재 상태 스냅샷 (get_state)")
    st.write(f"**thread_id**: `{thread_id}`")
    if not snapshot.values:
        st.info("아직 실행 전입니다. [⏸️ 실행 후 멈춤 확인]을 눌러 보세요.")
    elif snapshot.next:
        st.warning(f"⏸️ 멈춤 — 다음 대기 노드(next) = `{snapshot.next}` · 허용·수정·거절 중 하나를 선택하세요.")
    elif snapshot.values.get("decision") == "rejected":
        st.error(
            f"❌ 발송 거절 완료 — next = `()` · sent = `False` · 사유: {snapshot.values.get('reject_reason')}"
        )
    else:
        st.success(f"✅ 발송 완료 — next = `()` · decision = `{snapshot.values.get('decision')}` · sent = `True`")
    st.json(snapshot.values or {})

    with st.expander("📋 발송 / 거절 원장 상세", expanded=True):
        st.write("**발송 완료 원장 (`sent_ledger`)**")
        st.json(st.session_state.sent_ledger)
        st.write("**거절 차단 기록 (`rejected_ledger`)**")
        st.json(st.session_state.rejected_ledger)

st.divider()
st.subheader("3) ⏪ 타임 트래블: 체크포인트 이력 (get_state_history · 최신 → 과거)")
history = list(app.get_state_history(config))
if not history:
    st.caption("체크포인트가 아직 없습니다.")
for i, past in enumerate(history):
    step = past.metadata.get("step")
    c1, c2 = st.columns([4, 1])
    c1.write(
        f"`[{i}] step={step}` · next=`{past.next}` · decision=`{past.values.get('decision', '-')}` · "
        f"sent=`{past.values.get('sent')}` · draft=`{past.values.get('draft', '')[:36]}`"
    )
    if past.next and past.values.get("draft") and c2.button("⏪ 승인 대기로 되감기", key=f"replay-{i}"):
        # 발송 노드를 곧바로 우회 실행하지 않고, 해당 시점의 초안을 승인 대기(pending) 스냅샷으로 안전 복원
        app.update_state(
            config,
            {
                "draft": past.values.get("draft", ""),
                "sent": False,
                "decision": "pending",
                "reject_reason": "",
            },
            as_node="draft_notice",
        )
        st.rerun()
