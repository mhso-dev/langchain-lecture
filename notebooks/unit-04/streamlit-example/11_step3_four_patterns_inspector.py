"""Unit 04-11 Step 3: 4개 일상 워크플로 패턴 통합 인스펙터

실행: uv run streamlit run notebooks/unit-04/streamlit-example/11_step3_four_patterns_inspector.py
상단 라디오(st.radio)로 ① 체이닝 · ② 라우팅 · ③ 병렬화 + 부분 재시도 · ④ 평가자–최적화 네 패턴을 모두 전환해 추적합니다.
"""

from typing import Dict, List

import streamlit as st

from langchain_lecture import load_course_env
from langchain_lecture.nb_helpers import load_course_app
from langchain_lecture.workflow_lab import StepRecord, find_first_missing_step

load_course_env()
inspector_backend = load_course_app("unit-04")


def render_timeline(result: Dict, keywords: List[str]) -> None:
    """4개 패턴 중 어떤 실행 결과든 동일한 4열 지표 + StepRecord 아코디언으로 시각화합니다."""
    steps: List[StepRecord] = result["steps"]
    first_missing = find_first_missing_step(steps, keywords)
    summary = result["summary"]
    if "누락 시작" in summary:
        st.warning(f"⚠️ {summary}")
    else:
        st.success(summary)

    if "call_counts" in result:
        st.caption(f"검토자별 호출 횟수: {result['call_counts']} | 최종 성공 ID: {result['result_ids']}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("단계 수", f"{len(steps)}단계")
    c2.metric("총 지연 (ms)", f"{sum(s.duration_ms for s in steps):.0f} ms")
    c3.metric("입·출력 토큰", f"{sum(s.input_tokens for s in steps)} / {sum(s.output_tokens for s in steps)}")
    c4.metric("최초 누락 단계", first_missing.split(" (")[0] if first_missing else "없음 ✅")

    for s in steps:
        icon = {"ok": "✅", "warn": "⚠️", "fail": "❌"}.get(s.status, "•")
        with st.expander(
            f"{icon} Step {s.step_no} · {s.step_name} ({s.duration_ms:.0f} ms · {s.input_tokens}/{s.output_tokens} tok)",
            expanded=True,
        ):
            if s.keyword_hits:
                st.markdown(" ".join(f"{'🟢' if ok else '🔴'} `{kw}`" for kw, ok in s.keyword_hits.items()))
            if s.meta:
                st.caption(f"메타: {s.meta}")
            st.code(s.output_text, language=None)

    st.subheader("🏁 최종 결과")
    st.markdown(result["final_output"])


def main() -> None:
    st.set_page_config(page_title="Unit 04-11 Step 3 · 4패턴 통합 인스펙터", page_icon="🧭", layout="wide")
    st.title("🧭 Step 3 · Unit 04 4패턴 통합 워크플로 인스펙터")

    presets = inspector_backend.PRESETS
    pattern = st.radio("워크플로 패턴", list(presets), horizontal=True, key="pattern")
    memo, tokens = inspector_backend.select_example(pattern)
    text = st.text_area("입력", value=memo, height=90)
    kw_raw = st.text_input("추적할 필수 토큰(쉼표 구분)", value=tokens)
    keywords = [k.strip() for k in kw_raw.split(",") if k.strip()]

    include_step3 = True
    fail_target = "(없음)"
    if pattern.startswith("①"):
        include_step3 = st.checkbox("3단계(35자 요약) 포함", value=True, key="include_step3")
    elif pattern.startswith("③"):
        fail_target = st.selectbox("1차에 일부러 실패시킬 검토자", ["(없음)", *inspector_backend.REVIEWERS], key="fail_reviewer")

    inputs = (pattern, text, keywords, include_step3, fail_target)
    if st.button("▶ 실행", type="primary", key="run_btn"):
        with st.spinner("선택한 워크플로를 단계별로 실행 중..."):
            if pattern.startswith("①"):
                res = inspector_backend.run_chaining(text, keywords, include_step3=include_step3)
            elif pattern.startswith("②"):
                res = inspector_backend.run_routing(text)
            elif pattern.startswith("③"):
                res = inspector_backend.run_parallel_review(text, None if fail_target == "(없음)" else fail_target)
            else:
                res = inspector_backend.run_evaluator_optimizer(text, keywords)
            st.session_state["result"] = res
            st.session_state["last_inputs"] = inputs

    if st.session_state.get("last_inputs") == inputs:
        render_timeline(st.session_state["result"], keywords)


if __name__ == "__main__":
    main()
