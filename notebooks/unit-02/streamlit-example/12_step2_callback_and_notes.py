"""Unit 02 · 12강 Step 2 — on_click 콜백 카운터와 학습 메모 누적·초기화 완성 앱.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/12_step2_callback_and_notes.py
"""

import streamlit as st

st.set_page_config(page_title="12강 Step 2 · 콜백과 메모 상태 관리", page_icon="🔄", layout="wide")

# ① 최초 1회 초기화 가드: 카운터 3종과 기본 학습 메모 목록을 준비합니다.
if "rerun_seq" not in st.session_state:
    st.session_state["rerun_seq"] = 0
    st.session_state["safe_count"] = 0
    st.session_state["callback_count"] = 0
    st.session_state["notes"] = ["Responses API 기초 복습", "st.session_state 가드 익히기"]

st.session_state["rerun_seq"] += 1  # 파일이 1행부터 다시 실행될 때마다 +1


def increment_via_callback() -> None:
    """on_click 콜백: 다음 Rerun의 1행이 실행되기 '직전'에 먼저 호출됩니다."""
    st.session_state["callback_count"] += 1


# ② 사이드바: Rerun 횟수와 on_click 콜백 카운터 모니터
with st.sidebar:
    st.title("🔄 세션 상태 모니터")
    st.metric("스크립트 Rerun 횟수", f"{st.session_state['rerun_seq']}회")
    st.caption("콜백으로 상단 지표 즉시 올리기")
    st.metric("on_click 콜백 카운트", st.session_state["callback_count"])
    st.button(
        "⚡ +1 (on_click 콜백)",
        key="btn_callback",
        on_click=increment_via_callback,  # 함수 이름 뒤에 () 없음!
        width="stretch",
    )

st.title("🔄 Step 2. Rerun · 콜백 · 학습 메모 상태 관리")
col_bad, col_good = st.columns(2)

# ③ 실패 패턴 vs 성공 패턴 비교 (Step 1 구조 유지)
with col_bad:
    st.subheader("❌ 일반 변수 (`buggy_count = 0`)")
    buggy_count = 0
    if st.button("일반 변수 +1", key="btn_bad"):
        buggy_count += 1
    st.metric("일반 변수 값", buggy_count)
    st.error("스크립트가 1행부터 다시 실행되며 `buggy_count = 0`이 매번 실행됩니다.")

with col_good:
    st.subheader("✅ `st.session_state` 가드")
    if st.button("session_state +1", key="btn_good", type="primary"):
        st.session_state["safe_count"] += 1
    st.metric("session_state 누적 값", st.session_state["safe_count"])
    st.success("가드 덕분에 Rerun이 반복되어도 숫자가 계속 쌓입니다!")

# ④ 리스트 누적과 전체 초기화
st.divider()
st.subheader("📝 학습 메모 누적 & 전체 초기화")
new_note = st.text_input("새 학습 메모", key="note_input", placeholder="예: st.chat_input 원샷 제출 원리")
c_add, c_reset = st.columns(2)
if c_add.button("➕ 메모 추가", key="btn_add_note", width="stretch") and new_note.strip():
    st.session_state["notes"].append(new_note.strip())
    st.rerun()
if c_reset.button("🗑️ 전체 초기화", key="btn_reset_all", width="stretch"):
    st.session_state["notes"] = []
    st.session_state["safe_count"] = 0
    st.session_state["callback_count"] = 0
    st.rerun()

for idx, item in enumerate(st.session_state["notes"], 1):
    st.markdown(f"**{idx}.** {item}")
