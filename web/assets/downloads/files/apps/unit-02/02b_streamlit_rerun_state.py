"""Unit 02 · 12강 — Rerun 실행 원리와 st.session_state 비교 데모.

실행 (저장소 루트에서): uv run streamlit run apps/unit-02/02b_streamlit_rerun_state.py
"""

import streamlit as st

st.set_page_config(page_title="Unit 02 · Rerun vs session_state", page_icon="🔄", layout="wide")

# ① 최초 1회 초기화 가드: 사물함(session_state)에 키가 없을 때만 기본값을 넣습니다.
if "rerun_seq" not in st.session_state:
    st.session_state["rerun_seq"] = 0
    st.session_state["safe_count"] = 0
    st.session_state["callback_count"] = 0
    st.session_state["notes"] = ["Responses API 기초 복습", "st.session_state 가드 익히기"]

st.session_state["rerun_seq"] += 1  # 파일이 1행부터 다시 실행될 때마다 +1


def increment_via_callback():
    """on_click 콜백: 다음 Rerun의 1행이 실행되기 '직전'에 먼저 호출됩니다."""
    st.session_state["callback_count"] += 1


# ② 사이드바: 지금 세션 상태 들여다보기
with st.sidebar:
    st.title("🔄 세션 상태 모니터")
    st.metric("스크립트 Rerun 횟수", f"{st.session_state['rerun_seq']}회")
    st.caption("[선택 실습] 콜백으로 카운터 올리기")
    st.metric("on_click 콜백 카운트", st.session_state["callback_count"])
    st.button("⚡ +1 (on_click 콜백)", on_click=increment_via_callback, width="stretch")  # 함수 이름 뒤에 () 없음!

st.title("🔄 Rerun 원리와 `st.session_state` 비교")
col_bad, col_good = st.columns(2)

# ③ 실패 패턴: 일반 변수는 매 Rerun마다 다시 0이 됩니다.
with col_bad:
    st.subheader("❌ 일반 변수 (`buggy_count = 0`)")
    buggy_count = 0
    if st.button("일반 변수 +1", key="btn_bad"):
        buggy_count += 1
    st.metric("일반 변수 값", buggy_count)
    st.error("스크립트가 1행부터 다시 실행되며 `buggy_count = 0`이 매번 실행됩니다.")

# ④ 성공 패턴: session_state 값은 Rerun 사이에도 살아남습니다.
with col_good:
    st.subheader("✅ `st.session_state` 가드")
    if st.button("session_state +1", key="btn_good", type="primary"):
        st.session_state["safe_count"] += 1
    st.metric("session_state 누적 값", st.session_state["safe_count"])
    st.success("가드 덕분에 Rerun이 반복되어도 숫자가 계속 쌓입니다!")

# ⑤ 리스트 누적과 초기화
st.divider()
st.subheader("📝 [선택 실습] 메모 누적 & 초기화")
new_note = st.text_input("새 학습 메모", placeholder="예: st.chat_input 원샷 제출 원리")
c_add, c_reset = st.columns(2)
if c_add.button("➕ 메모 추가", width="stretch") and new_note.strip():
    st.session_state["notes"].append(new_note.strip())
    st.rerun()
if c_reset.button("🗑️ 전체 초기화", width="stretch"):
    st.session_state["notes"] = []
    st.session_state["safe_count"] = 0
    st.session_state["callback_count"] = 0
    st.rerun()

for idx, item in enumerate(st.session_state["notes"], 1):
    st.markdown(f"**{idx}.** {item}")
