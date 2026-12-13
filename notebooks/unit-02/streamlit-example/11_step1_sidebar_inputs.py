"""Unit 02 · 11강 Step 1 — 사이드바 입력 위젯 5종과 파이썬 반환 타입 확인.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/11_step1_sidebar_inputs.py
"""

import streamlit as st

st.set_page_config(page_title="11강 Step 1 · 사이드바 입력 위젯", page_icon="🎛️", layout="wide")

with st.sidebar:
    st.title("⚙️ 프롬프트 실험실 설정")
    model_name = st.selectbox("모델 선택 (→ str)", ["gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra"])
    tone = st.radio("답변 말투 (→ str)", ["친절한 튜터", "간결한 실무 보고", "핵심 요약 불릿"])
    temperature = st.slider("Temperature (→ float)", 0.0, 1.0, 0.3, 0.1)
    length_range = st.slider("답변 글자 수 범위 (→ tuple)", 50, 500, (100, 250), 50)
    include_examples = st.checkbox("Few-shot 예시 포함 (→ bool)", value=True)

st.title("🎛️ Step 1 · 사이드바 위젯 반환값 실시간 확인")
st.caption("모델 API 호출 없이 왼쪽 사이드바 위젯이 돌려주는 파이썬 값과 자료형을 즉시 확인합니다.")

sidebar_values = [
    ("model_name", model_name),
    ("tone", tone),
    ("temperature", temperature),
    ("length_range", length_range),
    ("include_examples", include_examples),
]
lines = [f"{name:<18} = {v!r:<22} (type: {type(v).__name__})" for name, v in sidebar_values]
st.code("\n".join(lines), language="text")
st.info(f"현재 선택 요약 · 모델={model_name} | 말투={tone} | Temperature={temperature:.1f}")
