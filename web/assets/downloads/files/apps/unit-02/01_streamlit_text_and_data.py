"""Unit 02 · 10강 — Streamlit 기초 ① 텍스트·표·지표 대시보드.

실행 (저장소 루트에서): uv run streamlit run apps/unit-02/01_streamlit_text_and_data.py
"""

import pandas as pd
import streamlit as st

# 페이지 설정은 맨 위에 한 번 둡니다 (탭 제목 · 아이콘 · 넓은 화면).
st.set_page_config(page_title="Unit 02 · 텍스트·표·지표", page_icon="📊", layout="wide")

# ─── 1. 제목과 마크다운 ─────────────────────────────────────────────
st.title("📊 나의 첫 Streamlit LLM 대시보드")
st.caption("HTML/CSS 없이 파이썬 파일 한 장으로 만드는 웹 화면")
st.markdown("마크다운으로 **굵게**, *기울임*, `인라인 코드`, :blue[**파란색 강조**]를 바로 쓸 수 있어요.")
st.divider()

# ─── 2. 핵심 지표 카드 (st.metric) ──────────────────────────────────
st.header("1. 핵심 지표 카드")
st.caption("세 카드의 숫자는 화면 연습용 예시입니다. 첫 카드의 값을 128회에서 129회로 바꿔 보세요.")
col1, col2, col3 = st.columns(3)  # 화면을 가로 3칸으로 나눕니다.
col1.metric("오늘 누적 API 호출", "128회", "+24회")
col2.metric("평균 응답 시간", "1.42초", "-0.31초", delta_color="inverse")  # 줄어드는 게 좋은 지표
col3.metric("누적 토큰 사용량", "48,200", "+6,150")
st.divider()

# ─── 3. 표: st.dataframe(정렬·검색 가능) vs st.table(고정 표) ──────────
st.header("2. 데이터 표")
model_df = pd.DataFrame(
    {
        "모델명": ["gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra"],
        "추천 용도": ["실습·빠른 프로토타입", "지시 준수·구조화 출력", "고난도 추론·복합 분석"],
        "상대 속도": ["매우 빠름", "빠름", "보통"],
    }
)
st.subheader("① st.dataframe — 정렬·검색·다운로드 가능")
st.dataframe(model_df, width="stretch", hide_index=True)
st.subheader("② st.table — 모든 행을 그대로 고정 출력")
st.table(model_df[["모델명", "추천 용도"]])
st.divider()

# ─── 4. 코드 블록 · 수식 · 상태 알림 배너 ──────────────────────────────
st.header("3. [참고] 코드 블록, 수식, 알림 배너")
st.code('print("Hello, Streamlit!")', language="python")
st.latex(r"\text{비용} = \text{입력 토큰} \times P_{in} + \text{출력 토큰} \times P_{out}")

st.info("ℹ️ st.info: 안내 문구나 사용 팁")
st.success("✅ st.success: 연결 성공·저장 완료")
st.warning("⚠️ st.warning: 답이 잘렸을 때처럼 주의가 필요할 때")
st.error("🚨 st.error: API 키 누락 같은 실패")
