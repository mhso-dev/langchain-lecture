"""Unit 06-10 LLMOps 평가 · 배포 게이트 대시보드 (SHIP / HOLD)

실행: uv run streamlit run apps/unit-06/01_eval_gate_dashboard.py
- 기본은 API 호출 없는 '샘플 시나리오'로 게이트 규칙을 체험합니다(make_sample_rows).
- 노트북 06-09/06-10에서 저장한 실험 결과 CSV(id, kw, cite, abstain, ground, avg, latency_sec, total_tokens)를 올리면 실제 결과로 판정합니다.
"""

import pandas as pd
import streamlit as st

from langchain_lecture.gate_lab import DEV_IDS, GATE_METRICS, build_diff_matrix, make_sample_rows, run_mini_release_gate

SCENARIOS = {  # 이름 → (기준선 행, 후보 행)
    "✅ 모든 지표 유지 + 일부 개선": (make_sample_rows({"Q02": {"cite": 0.5, "avg": 0.875}}), make_sample_rows()),
    "🛑 Q03 근거성 회귀 (VETO)": (make_sample_rows(), make_sample_rows({"Q03": {"ground": 0.0, "avg": 0.75}})),
    "🛑 핵심 문항 Q04 인용 회귀 (VETO)": (make_sample_rows(), make_sample_rows({"Q04": {"cite": 0.5, "avg": 0.875}})),
    "💸 품질 만점이지만 토큰·지연 예산 초과": (make_sample_rows(), make_sample_rows(lat=4.8, tok=3200)),
    "🧩 기준선 결과 1문항 누락": (make_sample_rows()[:-1], make_sample_rows()),
    "🧩 후보 ID 중복": (make_sample_rows(), make_sample_rows() + [make_sample_rows()[0]]),
    "🧩 후보 NaN 점수": (make_sample_rows(), make_sample_rows({"Q03": {"ground": float("nan")}})),
    "🧩 후보 inf 지연": (make_sample_rows(), make_sample_rows(lat=float("inf"))),
    "🧩 후보 결과 1문항 누락": (make_sample_rows(), make_sample_rows()[:-1]),
}


def load_rows(uploaded) -> list[dict]:
    """업로드한 CSV를 게이트 입력 형식(dict 목록)으로 바꿉니다."""
    return pd.read_csv(uploaded).to_dict("records")


st.set_page_config(page_title="06-10 평가 게이트 대시보드", page_icon="🚦", layout="wide")
st.title("🚦 LLMOps 평가 · 배포 게이트 대시보드")
st.caption("① ID 완전성·중복·유한성 검사 → ② 문항×지표 VETO(근거성·핵심 인용) → ③ 지연·토큰 예산 → ④ 평균 비교  ·  gate_lab.run_mini_release_gate")

with st.sidebar:
    st.header("⚙️ 입력")
    scenario = st.selectbox("샘플 시나리오 (API 0회)", list(SCENARIOS))
    base_file = st.file_uploader("기준선 결과 CSV (선택)", type="csv")
    cand_file = st.file_uploader("후보 결과 CSV (선택)", type="csv")
    max_lat = st.slider("평균 지연 상한 (초)", 1.0, 8.0, 4.0, 0.5)
    max_tok = st.slider("평균 토큰 상한", 500, 4000, 2000, 100)

base_rows, cand_rows = SCENARIOS[scenario]
if bool(base_file) != bool(cand_file):
    st.error("HOLD — 기준선과 후보 CSV를 모두 올려야 비교할 수 있습니다.")
    st.stop()
if base_file and cand_file:
    try:
        base_rows, cand_rows = load_rows(base_file), load_rows(cand_file)
    except (ValueError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
        st.error(f"HOLD — CSV를 읽을 수 없습니다: {exc}")
        st.stop()
    st.info("업로드한 실험 결과 CSV로 판정합니다.")

gate = run_mini_release_gate(base_rows, cand_rows, max_avg_latency_sec=max_lat, max_avg_tokens=max_tok)

# 1) 판정 배너: SHIP이면 초록, HOLD면 빨강 + 사유 목록
if gate["decision"] == "SHIP":
    st.success("## 🚀 SHIP — 배포 승인 (VETO · 예산 · 회귀 사유 없음)")
else:
    st.error("## ⛔ HOLD — 배포 보류\n" + "\n".join(f"- {r}" for r in gate["reasons"]))

# 2) 지표 카드: 평균 점수 변화 · 운영 예산 · 개선/회귀 셀 수
c1, c2, c3, c4 = st.columns(4)
c1.metric("평균 점수 (후보)", gate["avg_cand"], None if gate["avg_base"] != gate["avg_base"] else round(gate["avg_cand"] - gate["avg_base"], 3))
c2.metric("평균 지연 (초)", gate["avg_latency"], f"상한 {max_lat}", delta_color="off")
c3.metric("평균 토큰", gate["avg_tokens"], f"상한 {max_tok}", delta_color="off")
c4.metric("개선 ▲ / 회귀 ▼ 셀", f"{len(gate['improved'])} / {len(gate['regressed'])}")

# 3) 기준선 vs 후보 문항 × 지표 비교표 (누락이 없을 때만)
base_ids = {r.get("id") for r in base_rows}
cand_ids = {r.get("id") for r in cand_rows}
if gate.get("validation_passed", False):
    st.subheader("📊 기준선 vs 후보 — 문항 × 지표 비교표")
    diff = build_diff_matrix({r["id"]: r for r in base_rows}, {r["id"]: r for r in cand_rows})
    only_bad = st.toggle("🔻 회귀(▼)가 있는 문항만 보기", value=False)
    if only_bad:
        diff = diff[diff.apply(lambda row: any("▼" in str(v) for v in row.values), axis=1)]
    st.dataframe(diff, hide_index=True, width="stretch")
else:
    st.warning("비교표 생략 — 입력 완전성·유한성 검사를 통과하지 못했습니다.")

# 4) 후보 원시 점수표 (실패 문항 필터)
st.subheader("🧾 후보 문항별 원시 점수")
cand_df = pd.DataFrame(cand_rows)
if st.toggle("❌ 1.0 미만 지표가 있는 문항만 보기", value=False):
    cand_df = cand_df[(cand_df.reindex(columns=list(GATE_METRICS)).apply(pd.to_numeric, errors="coerce") < 1.0).any(axis=1)]
st.dataframe(cand_df, hide_index=True, width="stretch")
