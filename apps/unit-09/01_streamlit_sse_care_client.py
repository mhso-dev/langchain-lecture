"""Unit 09 · Streamlit SSE + HITL 3버튼 승인 클라이언트 — 서버 연동 + 내장 로컬 시뮬레이션 모드

① 서버 켜기 (터미널 1, 둘 중 하나)
   uv run uvicorn care_agent_api_lite:app --app-dir apps/unit-09 --port 8000   # DB 없이 바로 (추천 시작점)
   uv run uvicorn care_agent_api:app --app-dir apps/unit-09 --port 8000        # 본판 (PostgreSQL 컨테이너 필요)
② 앱 켜기 (터미널 2):  uv run streamlit run apps/unit-09/01_streamlit_sse_care_client.py
   백엔드를 아직 띄우지 않았더라도 사이드바의 [🧪 로컬 시뮬레이션 모드]가 켜져 있으면
   SSE 스트림 → interrupt 수신 → 허용(Approve)·수정 허용(Edit)·거절(Reject) 3버튼 흐름과 원장 변화를 즉시 체험할 수 있습니다.
같은 일을 하는 브라우저 코드: apps/unit-09/static/index.html 의 sendChat() · submitResumeDecisions()
"""

from __future__ import annotations

import json

import httpx
import streamlit as st

st.set_page_config(page_title="케어 에이전트 SSE + HITL 클라이언트", page_icon="🛎️", layout="wide")

with st.sidebar:
    st.header("⚙️ 연결 · 시뮬레이션 설정")
    api_base = st.text_input("API 주소", "http://127.0.0.1:8000")
    user_id = st.text_input("X-User-Id (로그인 사용자)", "user_alice")
    thread_id = st.text_input("thread_id (대화방 번호)", "th_streamlit_001")
    demo_mode = st.toggle(
        "🧪 로컬 시뮬레이션 모드 (서버 미기동 체험)",
        value=True,
        help="켜면 FastAPI 서버 없이도 SSE 스트림 + HITL 3버튼 승인/수정/거절과 원장 변화를 즉시 체험합니다.",
    )
    st.divider()
    st.subheader("🎯 원클릭 시나리오 프리셋")
    preset_read_clicked = st.button("📦 읽기 전용 주문 조회 (즉시 통과)", key="btn_preset_read", width="stretch")
    preset_refund_clicked = st.button("💳 고액 환불 요청 (HITL 승인 대기)", key="btn_preset_refund", width="stretch")
    reset_clicked = st.button("🔄 새 상담 초기화", key="btn_reset", width="stretch")

if reset_clicked or "log" not in st.session_state:
    st.session_state.log = []  # 화면에 다시 그릴 대화 기록 [(역할, 글)]
    st.session_state.pending = None  # 승인 대기 중인 interrupt 프레임 (없으면 None)
    st.session_state.order_status = "DELIVERED"
    st.session_state.refund_ledger = []  # 실제 승인/수정 승인된 환불 원장
    st.session_state.rejected_ledger = []  # 거절로 차단된 요청 이력
    st.session_state.last_sse_events = []

DEMO_READ_FRAMES = [
    {"type": "step", "node": "session_guard"},
    {"type": "tool", "tool": "get_order_detail", "order_id": "ORD-2026-1001"},
    {"type": "token", "text": "ORD-2026-1001(프리미엄 선물세트 68,000원)는 현재 "},
    {"type": "token", "text": "배송완료(DELIVERED) 상태입니다. 읽기 전용 조회라 승인 대기 없이 즉시 완료되었습니다."},
    {"type": "done"},
]

DEMO_REFUND_FRAMES = [
    {"type": "step", "node": "session_guard"},
    {"type": "tool", "tool": "get_order_detail", "order_id": "ORD-2026-1001"},
    {"type": "token", "text": "주문을 확인했습니다. "},
    {"type": "token", "text": "환불 실행 도구(`execute_refund_ticket`) 호출 전 담당자 승인을 요청합니다."},
    {
        "type": "interrupt",
        "interrupt_id": "demo-refund-1",
        "hitl_request": {
            "action_requests": [
                {
                    "name": "execute_refund_ticket",
                    "args": {
                        "order_id": "ORD-2026-1001",
                        "requested_krw": 68000,
                        "reason": "미개봉 선물세트 단순 변심 환불",
                    },
                }
            ],
            "review_configs": [
                {
                    "action_name": "execute_refund_ticket",
                    "allowed_decisions": ["approve", "edit", "reject"],
                }
            ],
        },
    },
]


def iter_sse_events(message: str):
    """POST /api/chat/stream 응답을 SSE 프레임(dict) 단위로 하나씩 꺼내 주는 제너레이터."""
    if demo_mode:
        is_refund = any(k in message for k in ("환불", "취소", "반품", "refund"))
        frames = DEMO_REFUND_FRAMES if is_refund else DEMO_READ_FRAMES
        for evt in frames:
            yield evt
        return

    body = {"thread_id": thread_id, "message": message}
    try:
        with httpx.stream(
            "POST",
            f"{api_base.rstrip('/')}/api/chat/stream",
            json=body,
            headers={"X-User-Id": user_id},
            timeout=60,
        ) as resp:
            if resp.status_code >= 400:
                yield {"type": "error", "detail": f"HTTP {resp.status_code}: {resp.read().decode()}"}
                return
            buffer = ""
            for text in resp.iter_text():
                buffer += text
                *frames, buffer = buffer.split("\n\n")
                for frame in frames:
                    if frame.startswith("data: "):
                        yield json.loads(frame[len("data: ") :])
    except httpx.ConnectError:
        yield {
            "type": "error",
            "detail": f"{api_base}에 연결할 수 없습니다. 서버를 켜거나 사이드바의 [🧪 로컬 시뮬레이션 모드]를 켜세요.",
        }


def send_decision(decision: dict) -> None:
    """[✅ 허용]/[✏️ 수정 허용]/[❌ 거절] 버튼 → POST /api/threads/{thread_id}/resume."""
    pending = st.session_state.pending or {}
    action = pending.get("hitl_request", {}).get("action_requests", [{}])[0]
    orig_args = dict(action.get("args", {}))
    decision_type = decision["type"]

    if demo_mode:
        if decision_type == "approve":
            st.session_state.order_status = "REFUNDED"
            entry = {
                "thread_id": thread_id,
                "decision": "approve",
                "order_id": orig_args.get("order_id", "ORD-2026-1001"),
                "refund_krw": orig_args.get("requested_krw", 68000),
                "reason": orig_args.get("reason", ""),
            }
            st.session_state.refund_ledger.append(entry)
            result = {
                "decision": "approve",
                "order_status": "REFUNDED",
                "response_text": f"(로컬 시뮬레이션) 원안 승인 완료 — {entry['refund_krw']:,}원 환불을 원장에 반영했습니다.",
            }
        elif decision_type == "edit":
            edited_args = decision.get("edited_action", {}).get("args", orig_args)
            st.session_state.order_status = "REFUNDED"
            entry = {
                "thread_id": thread_id,
                "decision": "edit",
                "order_id": edited_args.get("order_id", "ORD-2026-1001"),
                "refund_krw": int(edited_args.get("requested_krw", orig_args.get("requested_krw", 0))),
                "reason": str(edited_args.get("reason", "")),
            }
            st.session_state.refund_ledger.append(entry)
            result = {
                "decision": "edit",
                "order_status": "REFUNDED",
                "response_text": (
                    f"(로컬 시뮬레이션) 수정 승인 완료 — 금액을 {entry['refund_krw']:,}원"
                    f"(사유: {entry['reason']})으로 조정해 환불을 집행했습니다."
                ),
            }
        else:
            reject_msg = decision.get("message", "담당자 거절")
            st.session_state.rejected_ledger.append(
                {
                    "thread_id": thread_id,
                    "decision": "reject",
                    "order_id": orig_args.get("order_id", "ORD-2026-1001"),
                    "blocked_krw": orig_args.get("requested_krw", 68000),
                    "reason": reject_msg,
                }
            )
            result = {
                "decision": "reject",
                "order_status": st.session_state.order_status,
                "response_text": f"(로컬 시뮬레이션) 환불 요청을 거절했습니다 ({reject_msg}). 원장 변동 0건 보호.",
            }
    else:
        url = f"{api_base.rstrip('/')}/api/threads/{thread_id}/resume"
        try:
            resp = httpx.post(
                url,
                json={"decisions": [decision]},
                headers={"X-User-Id": user_id},
                timeout=60,
            )
            if resp.status_code < 400:
                result = resp.json()
                st.session_state.order_status = result.get("order_status", st.session_state.order_status)
                if decision_type in ("approve", "edit"):
                    used_args = decision.get("edited_action", {}).get("args", orig_args)
                    st.session_state.refund_ledger.append(
                        {
                            "thread_id": thread_id,
                            "decision": decision_type,
                            "order_id": used_args.get("order_id", "ORD-2026-1001"),
                            "refund_krw": used_args.get("requested_krw", 0),
                            "reason": used_args.get("reason", ""),
                        }
                    )
                else:
                    st.session_state.rejected_ledger.append(
                        {
                            "thread_id": thread_id,
                            "decision": "reject",
                            "order_id": orig_args.get("order_id", "ORD-2026-1001"),
                            "reason": decision.get("message", ""),
                        }
                    )
            else:
                result = {"decision": f"HTTP {resp.status_code}", "response_text": resp.text}
        except httpx.ConnectError:
            result = {
                "decision": "connect_error",
                "order_status": st.session_state.order_status,
                "response_text": f"{api_base} 연결 실패 — 로컬 시뮬레이션 모드를 켜거나 서버를 확인하세요.",
            }

    st.session_state.log.append(
        (
            "assistant",
            f"**[{result.get('decision', decision_type)}]** {result.get('response_text', '')}  \n"
            f"원장 상태: `{result.get('order_status', st.session_state.order_status)}`",
        )
    )
    st.session_state.pending = None


def dispatch_prompt(prompt_text: str) -> None:
    st.session_state.log.append(("user", prompt_text))
    st.session_state.last_sse_events = []
    answer = ""
    for evt in iter_sse_events(prompt_text):
        st.session_state.last_sse_events.append(evt)
        if evt["type"] == "token":
            answer += evt["text"]
        elif evt["type"] == "interrupt":
            st.session_state.pending = evt
        elif evt["type"] == "error":
            answer = f"⚠️ 오류: {evt['detail']}"
    st.session_state.log.append(("assistant", answer or "(텍스트 없음)"))


st.title("🛎️ 케어 에이전트 — SSE 스트리밍 + 3버튼 HITL 승인 콘솔")
st.caption(
    "SSE 스트림에서 interrupt(HITLRequest) 수신 시 허용(Approve)·금액·사유 수정 허용(Edit)·거절(Reject) 버튼으로 "
    "`POST /api/threads/{thread_id}/resume`을 호출합니다."
)

# ── 상단 실시간 원장 메트릭 ──
m1, m2, m3, m4 = st.columns(4)
m1.metric("모드", "🧪 로컬 시뮬레이션" if demo_mode else "🌐 FastAPI 서버")
m2.metric("환불 승인 원장 건수", len(st.session_state.refund_ledger))
m3.metric("거절 차단 건수", len(st.session_state.rejected_ledger))
m4.metric("주문 원장 상태", st.session_state.order_status)

if preset_read_clicked and st.session_state.pending is None:
    dispatch_prompt("ORD-2026-1001 배송 상태를 조회해 주세요.")
    st.rerun()

if preset_refund_clicked and st.session_state.pending is None:
    dispatch_prompt("ORD-2026-1001 미개봉 선물세트 68,000원 환불해 주세요.")
    st.rerun()

for role, text in st.session_state.log:
    st.chat_message(role).markdown(text)

prompt = st.chat_input(
    "예) ORD-2026-1001 미개봉 선물세트 환불해 주세요",
    disabled=st.session_state.pending is not None,
)
if prompt:
    dispatch_prompt(prompt)
    st.rerun()

if st.session_state.pending:
    hitl_req = st.session_state.pending["hitl_request"]
    action = hitl_req["action_requests"][0]
    args = action.get("args", {})
    review_cfgs = hitl_req.get("review_configs") or []
    matched_cfg = next((rc for rc in review_cfgs if rc.get("action_name") == action.get("name")), None)
    allowed_decisions = set(
        (matched_cfg or (review_cfgs[0] if review_cfgs else {})).get(
            "allowed_decisions", ["approve", "edit", "reject"]
        )
    )
    can_edit = "edit" in allowed_decisions
    with st.container(border=True):
        st.warning(f"⏸️ 담당자 HITL 승인 대기 — 도구: `{action['name']}` (허용 결정: `{sorted(allowed_decisions)}`)")
        st.json(args)
        c_amt, c_rsn = st.columns([1, 2])
        edit_amount = c_amt.number_input(
            "수정 환불 금액 (원 · Edit 허용 도구에서만 반영)",
            min_value=0,
            max_value=500000,
            value=int(args.get("requested_krw", 68000)),
            step=1000,
            disabled=not can_edit,
            key="edit_amount",
        )
        edit_reason = c_rsn.text_input(
            "수정/거절 사유 (Edit·Reject 시 반영)",
            value=str(args.get("reason", "반품 배송비 3,000원 차감 부분 환불")),
            key="edit_reason",
        )
        b1, b2, b3 = st.columns(3)
        if b1.button(
            "✅ 허용 (Approve)",
            key="btn_approve",
            type="primary",
            disabled="approve" not in allowed_decisions,
            width="stretch",
        ):
            send_decision({"type": "approve"})
            st.rerun()
        if b2.button(
            "✏️ 금액·사유 수정 허용 (Edit)",
            key="btn_edit",
            disabled=not can_edit,
            width="stretch",
        ):
            send_decision(
                {
                    "type": "edit",
                    "edited_action": {
                        "name": action["name"],
                        "args": {**args, "requested_krw": int(edit_amount), "reason": edit_reason},
                    },
                }
            )
            st.rerun()
        if b3.button(
            "❌ 거절 (Reject)",
            key="btn_reject",
            disabled="reject" not in allowed_decisions,
            width="stretch",
        ):
            send_decision({"type": "reject", "message": edit_reason or "담당자 반려: 단순 문의로 전환"})
            st.rerun()

with st.expander("📋 환불 원장 / 거절 기록 · 최근 SSE 이벤트 로그", expanded=False):
    st.write("**승인된 환불 원장 (`refund_ledger`)**")
    st.json(st.session_state.refund_ledger)
    st.write("**거절 차단 이력 (`rejected_ledger`)**")
    st.json(st.session_state.rejected_ledger)
    st.write("**최근 SSE 프레임**")
    events = st.session_state.last_sse_events
    if events:
        st.code(" → ".join(event["type"] for event in events), language=None)
        st.caption("done은 완료, interrupt는 승인 대기, error는 오류입니다. 로컬 예시를 바꿀 때는 새 상담 초기화를 누르세요.")
    st.json(st.session_state.last_sse_events)
