"""Unit 09 · Streamlit SSE + HITL 클라이언트 — 브라우저 JS를 읽기 전에 '같은 흐름'을 익숙한 파이썬으로 먼저 체험합니다.

① 서버 켜기 (터미널 1, 둘 중 하나)
   uv run uvicorn care_agent_api_lite:app --app-dir apps/unit-09 --port 8000   # DB 없이 바로 (추천 시작점)
   uv run uvicorn care_agent_api:app --app-dir apps/unit-09 --port 8000        # 본판 (PostgreSQL 컨테이너 필요)
② 앱 켜기 (터미널 2):  uv run streamlit run apps/unit-09/01_streamlit_sse_care_client.py
   서버를 아직 못 켰다면 사이드바의 [🧪 데모 모드]를 켜면 가짜 SSE 프레임으로 화면 흐름만 볼 수 있습니다.
같은 일을 하는 브라우저 코드: apps/unit-09/static/index.html 의 sendChat() · submitResumeDecisions()
"""
import json
import time

import httpx
import streamlit as st

st.set_page_config(page_title="케어 에이전트 SSE 클라이언트", page_icon="🛎️")

with st.sidebar:
    api_base = st.text_input("API 주소", "http://127.0.0.1:8000")
    user_id = st.text_input("X-User-Id (로그인 사용자)", "user_alice")
    thread_id = st.text_input("thread_id (대화방 번호)", "th_streamlit_001")
    demo_mode = st.toggle("🧪 데모 모드 (서버 없이)", value=False)

if "log" not in st.session_state:
    st.session_state.log = []  # 화면에 다시 그릴 대화 기록 [(역할, 글)]
if "pending" not in st.session_state:
    st.session_state.pending = None  # 승인 대기 중인 interrupt 프레임 (없으면 None)

DEMO_FRAMES = [  # 데모 모드에서 서버 대신 흘려보낼 SSE 이벤트들
    {"type": "step", "node": "session_guard"},
    {"type": "tool", "tool": "get_order_detail", "order_id": "ORD-2026-1001"},
    {"type": "token", "text": "주문을 확인했습니다. "},
    {"type": "token", "text": "환불 실행 전 담당자 승인을 요청합니다."},
    {"type": "interrupt", "interrupt_id": "demo-1", "hitl_request": {
        "action_requests": [{"name": "execute_refund_ticket", "args": {"order_id": "ORD-2026-1001", "requested_krw": 68000}}],
        "review_configs": [{"action_name": "execute_refund_ticket", "allowed_decisions": ["approve", "reject"]}]}},
]


def iter_sse_events(message: str):
    """POST /api/chat/stream 응답을 SSE 프레임(dict) 단위로 하나씩 꺼내 주는 제너레이터."""
    if demo_mode:
        for evt in DEMO_FRAMES:
            time.sleep(0.3)
            yield evt
        return
    body = {"thread_id": thread_id, "message": message}
    try:
        with httpx.stream("POST", f"{api_base}/api/chat/stream", json=body,
                          headers={"X-User-Id": user_id}, timeout=60) as resp:
            if resp.status_code >= 400:  # 1층 방어: 스트림이 시작되기 전의 HTTP 오류(401/403/409/502)
                yield {"type": "error", "detail": f"HTTP {resp.status_code}: {resp.read().decode()}"}
                return
            buffer = ""
            for text in resp.iter_text():  # 한글이 바이트 중간에서 잘려도 httpx가 알아서 이어 붙여 줍니다
                buffer += text
                *frames, buffer = buffer.split("\n\n")  # 마지막 조각(미완성)은 buffer에 남김 = JS parts.pop()
                for frame in frames:
                    if frame.startswith("data: "):
                        yield json.loads(frame[len("data: "):])
    except httpx.ConnectError:
        yield {"type": "error", "detail": f"{api_base}에 연결할 수 없습니다. 맨 위 docstring의 uvicorn 명령으로 서버를 켜세요."}


def send_decision(decision: dict) -> None:
    """[✅ 승인]/[❌ 거절] 버튼 → POST /api/threads/{thread_id}/resume (본문: {"decisions": [...]})."""
    if demo_mode:
        result = {"decision": decision["type"], "order_status": "REFUNDED" if decision["type"] == "approve" else "DELIVERED",
                  "response_text": "(데모) 담당자 결정을 반영했습니다."}
    else:
        resp = httpx.post(f"{api_base}/api/threads/{thread_id}/resume", json={"decisions": [decision]},
                          headers={"X-User-Id": user_id}, timeout=60)
        result = resp.json() if resp.status_code < 400 else {"decision": f"HTTP {resp.status_code}", "response_text": resp.text}
    st.session_state.log.append(
        ("assistant", f"**[{result['decision']}]** {result.get('response_text', '')}  \n원장 상태: `{result.get('order_status')}`"))
    st.session_state.pending = None


st.title("🛎️ 케어 에이전트 — SSE 스트리밍 + HITL 승인")
st.caption("token 프레임은 말풍선에 이어 붙이고, interrupt 프레임이 오면 승인 카드를 띄웁니다.")
for role, text in st.session_state.log:
    st.chat_message(role).markdown(text)

prompt = st.chat_input("예) ORD-2026-1001 미개봉 선물세트 환불해 주세요", disabled=st.session_state.pending is not None)
if prompt:
    st.session_state.log.append(("user", prompt))
    st.chat_message("user").markdown(prompt)
    with st.chat_message("assistant"):
        status, bubble, answer = st.empty(), st.empty(), ""
        for evt in iter_sse_events(prompt):
            if evt["type"] == "token":
                answer += evt["text"]
                bubble.markdown(answer + "▌")  # 커서 모양을 붙여 '타이핑 중' 효과
            elif evt["type"] in ("step", "tool"):
                status.caption(f"⚙️ {evt['type']}: {evt.get('node') or evt.get('tool')}")
            elif evt["type"] == "interrupt":
                st.session_state.pending = evt
            elif evt["type"] == "error":  # 2층 방어: 스트림 도중 오류 프레임도 같은 배너로
                st.error(evt["detail"])
        bubble.markdown(answer or "(텍스트 없음)")
    st.session_state.log.append(("assistant", answer or "(텍스트 없음)"))
    st.rerun()  # 승인 카드·입력창 잠금을 새 상태로 다시 그립니다

if st.session_state.pending:
    action = st.session_state.pending["hitl_request"]["action_requests"][0]
    with st.container(border=True):
        st.warning(f"⏸️ 담당자 승인 대기: `{action['name']}`")
        st.json(action["args"])
        col_ok, col_no = st.columns(2)
        if col_ok.button("✅ 환불 승인", type="primary", width="stretch"):
            send_decision({"type": "approve"})
            st.rerun()
        if col_no.button("❌ 환불 거절", width="stretch"):
            send_decision({"type": "reject", "message": "담당자 반려: 단순 문의로 전환"})
            st.rerun()
