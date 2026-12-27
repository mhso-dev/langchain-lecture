"""Unit 02 · 10강 Step 3 — 표 비교(st.dataframe vs st.table)까지 합친 완성 대시보드.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/10_step3_tables_dashboard.py
"""

import pandas as pd
import streamlit as st

st.set_page_config(page_title="10강 Step 3 · 텍스트·표·지표 대시보드", page_icon="📊", layout="wide")

st.title("📊 나의 첫 Streamlit LLM 대시보드")
st.caption("Step 3 · 텍스트·KPI 지표 카드·데이터 표를 한 화면에 조립한 완성 대시보드")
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

# ─── 2. 데이터 표: st.dataframe vs st.table ─────────────────────────
st.header("2. 데이터 표 비교")
model_df = pd.DataFrame(
    {
        "모델명": ["gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra"],
        "추천 용도": ["실습·빠른 프로토타입", "지시 준수·구조화 출력", "고난도 추론·복합 분석"],
        "상대 속도": ["매우 빠름", "빠름", "보통"],
    }
)
st.subheader("① st.dataframe — 정렬·검색·CSV 다운로드 가능")
st.dataframe(model_df, width="stretch", hide_index=True)
st.subheader("② st.table — 모든 행을 스크롤 없이 그대로 고정 출력")
st.table(model_df[["모델명", "추천 용도"]])
st.divider()

# ─── 3. 코드 블록 · 수식 · 상태 알림 배너 ────────────────────────────
st.header("3. 코드 블록, 수식, 알림 배너")
st.code('print("Hello, Streamlit!")', language="python")
st.latex(r"\text{비용} = \text{입력 토큰} \times P_{in} + \text{출력 토큰} \times P_{out}")

st.info("ℹ️ st.info: 안내 문구나 사용 팁")
st.success("✅ st.success: 연결 성공·저장 완료")
st.warning("⚠️ st.warning: 답이 잘렸을 때처럼 주의가 필요할 때")
st.error("🚨 st.error: API 키 누락 같은 실패")
