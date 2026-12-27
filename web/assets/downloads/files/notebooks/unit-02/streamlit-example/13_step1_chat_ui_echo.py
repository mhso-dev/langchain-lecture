"""Unit 02 · 13강 Step 1 — 과금 없는($0) 에코 채팅 UI와 원샷 제출(st.chat_input) 흐름.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/13_step1_chat_ui_echo.py
"""

import streamlit as st

st.set_page_config(page_title="13강 Step 1 · 에코 채팅 UI ($0)", page_icon="💬")

# ① 세션 상태 초기화: 처음 접속했을 때 딱 한 번만 대화 목록과 카운터를 준비합니다.
if "messages" not in st.session_state:
    st.session_state["messages"] = []
    st.session_state["send_count"] = 0
    st.session_state["rerun_count"] = 0

st.session_state["rerun_count"] += 1  # 슬라이더 조작·메시지 제출 등 매 Rerun마다 +1

# ② 사이드바: Rerun 유발용 슬라이더와 Rerun vs 메시지 전송 횟수 비교 지표
with st.sidebar:
    st.title("⚙️ Step 1 채팅 실험실 ($0)")
    temperature = st.slider("Temperature (슬라이더 Rerun 실험)", 0.0, 1.0, 0.3, 0.1, key="temp_slider")
    st.divider()
    st.metric("스크립트 Rerun", f"{st.session_state['rerun_count']}회")
    st.metric("메시지 전송 횟수", f"{st.session_state['send_count']}회")
    if st.button("🔄 새 대화 시작", key="btn_reset_chat", width="stretch"):
        st.session_state["messages"] = []
        st.session_state["send_count"] = 0
        st.rerun()

# ③ 메인 화면: 저장된 대화를 매 Rerun마다 처음부터 말풍선으로 다시 그립니다.
st.title("💬 Step 1. 과금 없는($0) 멀티턴 채팅 UI 뼈대")
st.caption("질문을 1회 전송한 뒤 왼쪽 Temperature 슬라이더를 움직여 Rerun 횟수와 전송 횟수를 비교하세요.")

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ④ 원샷 제출 가드: 새 메시지를 제출한 그 Rerun에서만 블록 안으로 진입합니다(슬라이더 변경 시 None).
if prompt := st.chat_input("반품 기한 알려 줘 → 개봉 후에도 가능해? (한 문장씩 전송 · $0)"):
    turn_no = st.session_state["send_count"] + 1
    reply = f"[에코 응답 #{turn_no} · temp={temperature:.1f}] '{prompt}' 메시지를 기록했습니다."
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        st.markdown(reply)

    st.session_state["messages"].extend([
        {"role": "user", "content": prompt},
        {"role": "assistant", "content": reply},
    ])
    st.session_state["send_count"] += 1
    st.rerun()  # 사이드바의 전송 횟수를 최신 값으로 즉시 갱신
