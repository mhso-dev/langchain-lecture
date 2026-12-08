"""Unit 02 · 12강 Step 1 — 일반 변수(buggy_count = 0) vs st.session_state 비교.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/12_step1_rerun_bug_vs_state.py
"""

import streamlit as st

st.set_page_config(page_title="12강 Step 1 · Rerun vs session_state", page_icon="🔄", layout="wide")

# ① 최초 1회 초기화 가드: 사물함(session_state)에 키가 없을 때만 기본값을 넣습니다.
if "rerun_seq" not in st.session_state:
    st.session_state["rerun_seq"] = 0
    st.session_state["safe_count"] = 0

st.session_state["rerun_seq"] += 1  # 파일이 1행부터 다시 실행될 때마다 +1

with st.sidebar:
    st.title("🔄 Step 1 상태 모니터")
    st.metric("스크립트 Rerun 횟수", f"{st.session_state['rerun_seq']}회")

st.title("🔄 Step 1. 일반 변수 vs `st.session_state` 비교")
st.caption("왼쪽 버튼과 오른쪽 버튼을 각각 3번 연속 클릭해 숫자가 어떻게 달라지는지 확인해 보세요.")
col_bad, col_good = st.columns(2)

# ② 실패 패턴: 일반 변수는 매 Rerun마다 다시 0이 됩니다.
with col_bad:
    st.subheader("❌ 일반 변수 (`buggy_count = 0`)")
    buggy_count = 0
    if st.button("일반 변수 +1", key="btn_bad"):
        buggy_count += 1
    st.metric("일반 변수 값", buggy_count)
    st.error("스크립트가 1행부터 다시 실행되며 `buggy_count = 0`이 매번 실행되어 0 → 1에 머뭅니다.")

# ③ 성공 패턴: session_state 값은 Rerun 사이에도 살아남습니다.
with col_good:
    st.subheader("✅ `st.session_state` 가드")
    if st.button("session_state +1", key="btn_good", type="primary"):
        st.session_state["safe_count"] += 1
    st.metric("session_state 누적 값", st.session_state["safe_count"])
    st.success("초기화 가드 덕분에 Rerun이 반복되어도 1, 2, 3... 계속 누적됩니다!")
