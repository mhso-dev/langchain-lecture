"""Unit 02 · 11강 Step 2 — 메인 2:1 컬럼 분할(st.columns)과 버튼(st.button) 반응.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/11_step2_columns_and_button.py
"""

import streamlit as st

st.set_page_config(page_title="11강 Step 2 · 2단 컬럼과 버튼", page_icon="🎛️", layout="wide")

with st.sidebar:
    st.title("⚙️ 프롬프트 실험실 설정")
    model_name = st.selectbox("모델 선택 (→ str)", ["gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra"])
    tone = st.radio("답변 말투 (→ str)", ["친절한 튜터", "간결한 실무 보고", "핵심 요약 불릿"])
    temperature = st.slider("Temperature (→ float)", 0.0, 1.0, 0.3, 0.1)
    length_range = st.slider("답변 글자 수 범위 (→ tuple)", 50, 500, (100, 250), 50)
    include_examples = st.checkbox("Few-shot 예시 포함 (→ bool)", value=True)

st.title("🎛️ Step 2 · 2:1 컬럼 분할과 요약 카드")
st.caption("왼쪽 2칸에는 사용자 입력창을, 오른쪽 1칸에는 사이드바·입력창과 연동되는 요약 카드를 배치합니다.")

col_input, col_preview = st.columns([2, 1])

with col_input:
    st.subheader("1. 사용자 입력")
    user_name = st.text_input("학습자 이름 (→ str)", value="민수")
    topics = st.multiselect(
        "관심 주제 (→ list[str])",
        ["토큰화", "프롬프트 설계", "구조화 출력", "멀티턴 대화", "Streamlit"],
        default=["프롬프트 설계", "Streamlit"],
    )
    user_question = st.text_area(
        "질문 초안 (→ str)",
        value="멀티턴 대화에서 이전 질문을 기억하게 하려면?",
        height=100, help="질문을 ‘일정에서 장소가 빠지면 어떤 필드를 확인할까요?’로 바꾸고 조립된 마지막 줄을 비교하세요.",
    )
    clicked = st.button("🚀 프롬프트 조립 확인 (→ bool)", type="primary")

with col_preview:
    st.subheader("2. 현재 선택 요약")
    st.metric("선택된 모델", model_name)
    st.metric("Temperature", f"{temperature:.1f}")
    st.metric("선택 주제 수", f"{len(topics)}개")
    if clicked:
        st.success(f"✅ {user_name}님, 버튼이 눌렸습니다! (이번 실행에서만 True)")
