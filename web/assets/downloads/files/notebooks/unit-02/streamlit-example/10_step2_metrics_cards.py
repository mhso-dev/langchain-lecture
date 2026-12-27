"""Unit 02 · 10강 Step 2 — 3열 KPI 지표 카드(st.metric) 추가와 실시간 Rerun 확인.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/10_step2_metrics_cards.py
"""

import streamlit as st

st.set_page_config(page_title="10강 Step 2 · KPI 지표 카드", page_icon="📊", layout="wide")

st.title("📊 나의 첫 Streamlit LLM 대시보드")
st.caption("Step 2 · 제목 아래 3열 핵심 지표 카드(st.metric)를 추가한 화면")
st.markdown("마크다운으로 **굵게**, *기울임*, `인라인 코드`, :blue[**파란색 강조**]를 바로 쓸 수 있어요.")
st.divider()

# ─── 1. 핵심 지표 카드 (st.metric) ──────────────────────────────────
st.header("1. 핵심 지표 카드 (KPI)")
st.caption("🧪 미션: 첫 카드의 '128회'를 '129회'로 고쳐 저장한 뒤 브라우저 우측 상단 Rerun으로 변화를 확인해 보세요!")

col1, col2, col3 = st.columns(3)
col1.metric("오늘 누적 API 호출", "128회", "+24회")
col2.metric("평균 응답 시간", "1.42초", "-0.31초", delta_color="inverse")
col3.metric("누적 토큰 사용량", "48,200", "+6,150")
st.divider()

# ─── 2. 코드 블록 · 수식 · 상태 알림 배너 ────────────────────────────
st.header("2. 코드 블록, 수식, 알림 배너")
st.code('print("Hello, Streamlit!")', language="python")
st.latex(r"\text{비용} = \text{입력 토큰} \times P_{in} + \text{출력 토큰} \times P_{out}")

st.info("ℹ️ st.info: 안내 문구나 사용 팁")
st.success("✅ st.success: 연결 성공·저장 완료")
st.warning("⚠️ st.warning: 답이 잘렸을 때처럼 주의가 필요할 때")
st.error("🚨 st.error: API 키 누락 같은 실패")
