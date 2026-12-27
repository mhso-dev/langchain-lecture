"""Unit 02 · 10강 Step 1 — 첫 화면: 제목·마크다운·코드·수식·4종 상태 배너.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/10_step1_text_and_banners.py
"""

import streamlit as st

# 페이지 설정은 스크립트 맨 위에서 가장 먼저 한 번만 호출합니다.
st.set_page_config(page_title="10강 Step 1 · 텍스트와 배너", page_icon="📊", layout="wide")

st.title("📊 나의 첫 Streamlit LLM 대시보드")
st.caption("Step 1 · HTML/CSS 없이 파이썬 함수 호출 순서대로 쌓는 웹 화면")
st.markdown("마크다운으로 **굵게**, *기울임*, `인라인 코드`, :blue[**파란색 강조**]를 바로 쓸 수 있어요.")
st.divider()

st.subheader("1. 코드 블록과 토큰 비용 수식")
st.code('print("Hello, Streamlit!")', language="python")
st.latex(r"\text{비용} = \text{입력 토큰} \times P_{in} + \text{출력 토큰} \times P_{out}")

st.subheader("2. 네 가지 상태 알림 배너")
st.info("ℹ️ st.info: 안내 문구나 사용 팁")
st.success("✅ st.success: 연결 성공·저장 완료")
st.warning("⚠️ st.warning: 답이 잘렸을 때처럼 주의가 필요할 때")
st.error("🚨 st.error: API 키 누락 같은 실패")
