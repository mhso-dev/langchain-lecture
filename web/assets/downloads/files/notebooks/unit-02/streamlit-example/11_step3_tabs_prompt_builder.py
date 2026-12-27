"""Unit 02 · 11강 Step 3 — 탭(st.tabs) 프롬프트 조립기와 위젯 반환 타입 표 완성 앱.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/11_step3_tabs_prompt_builder.py
"""

import pandas as pd
import streamlit as st

st.set_page_config(page_title="11강 Step 3 · 위젯과 레이아웃 완성", page_icon="🎛️", layout="wide")

# ─── 1. 사이드바 설정 위젯 ───────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ 프롬프트 실험실 설정")
    model_name = st.selectbox("모델 선택 (→ str)", ["gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra"])
    tone = st.radio("답변 말투 (→ str)", ["친절한 튜터", "간결한 실무 보고", "핵심 요약 불릿"])
    temperature = st.slider("Temperature (→ float)", 0.0, 1.0, 0.3, 0.1)
    length_range = st.slider("답변 글자 수 범위 (→ tuple)", 50, 500, (100, 250), 50)
    include_examples = st.checkbox("Few-shot 예시 포함 (→ bool)", value=True)

# ─── 2. 메인 2:1 컬럼: 입력창과 실시간 요약 카드 ─────────────────────────
st.title("🎛️ 입력 위젯과 레이아웃 실험실")
st.caption("Step 3 · 모델 API 호출 없이 사이드바·입력창 변수로 프롬프트 문자열과 타입 표를 실시간 조립합니다.")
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

# ─── 3. 하단 탭(st.tabs): 조립된 프롬프트 vs 위젯 반환값 & 타입 ──────────
st.divider()
tab_prompt, tab_types = st.tabs(["📝 조립된 프롬프트", "🔍 위젯 반환값 & 타입"])

with tab_prompt:
    assembled_prompt = (
        f"[모델={model_name} | temp={temperature:.1f}]\n"
        f"[역할] '{tone}' 스타일의 AI 강사\n"
        f"[학습자] {user_name}\n"
        f"[관심 키워드] {', '.join(topics) or '없음'}\n"
        f"[답변 길이] {length_range[0]}~{length_range[1]}자\n"
        f"[예시] {'포함' if include_examples else '생략'}\n"
        f"[질문] {user_question}"
    )
    st.code(assembled_prompt, language="text")

with tab_types:
    widgets = [
        ("st.selectbox", model_name),
        ("st.radio", tone),
        ("st.slider", temperature),
        ("st.slider (범위)", length_range),
        ("st.checkbox", include_examples),
        ("st.text_input", user_name),
        ("st.multiselect", topics),
        ("st.button", clicked),
    ]
    rows = [{"위젯": w, "현재 값": repr(v), "파이썬 타입": type(v).__name__} for w, v in widgets]
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

with st.expander("💡 버튼을 누른 뒤 다른 위젯을 건드리면 왜 다시 False가 될까요?"):
    st.markdown("`st.button()`은 **클릭한 그 실행에서만 True**를 반환합니다. 재실행(Rerun)과 상태 유지는 12강에서 배웁니다!")
