"""Unit 04-11 Step 1 ($0 UI 골격): 고정 StepRecord 타임라인 렌더러

실행: uv run streamlit run notebooks/unit-04/streamlit-example/11_step1_timeline_renderer.py
API 호출 없이 3단계 샘플 기록으로 상단 4열 지표(st.metric)와 최초 누락 경고 배너가 바뀌는 과정을 확인합니다.
"""

from typing import List

import streamlit as st

from langchain_lecture.workflow_lab import (
    StepRecord,
    check_keywords,
    check_policy_signals,
    find_first_missing_step,
)

KEYWORDS = ["SPRING", "25,000원", "SPRING10", "볼링장"]


def _sample_step(no: int, name: str, text: str, ms: float, in_tok: int, out_tok: int) -> StepRecord:
    return StepRecord(
        step_no=no,
        step_name=name,
        output_text=text,
        duration_ms=ms,
        input_tokens=in_tok,
        output_tokens=out_tok,
        keyword_hits=check_keywords(text, KEYWORDS),
        policy_warnings=check_policy_signals(text),
    )


SAMPLE_STEPS: List[StepRecord] = [
    _sample_step(
        1,
        "요구사항 추출 (responses.parse)",
        '{\n  "event_name": "서울숲 SPRING 피크닉",\n  "fee_krw": "25,000원",\n'
        '  "rain_plan": "우천 시 야외 피크닉 취소 후 실내 볼링장 전환",\n  "promo_code": "SPRING10"\n}',
        820.0,
        410,
        95,
    ),
    _sample_step(
        2,
        "정중한 공지문 작성",
        "- 이번 주말 '서울숲 SPRING 피크닉' 모임을 진행합니다 (참가비 25,000원).\n"
        "- 우천 시 야외 피크닉을 취소하고 실내 볼링장으로 전환합니다.\n"
        "- 신청 시 할인 코드 SPRING10을 입력해 주세요.",
        940.0,
        180,
        82,
    ),
    _sample_step(
        3,
        "35자 단톡방 요약 (유실 재현)",
        "이번 주말 서울숲 SPRING 피크닉 모임 안내!",
        510.0,
        125,
        14,
    ),
]


def render_timeline(steps: List[StepRecord], keywords: List[str], final_output: str) -> None:
    """공통 StepRecord 리스트를 받아 배너 · 4열 지표 · 단계별 카드를 그립니다."""
    first_missing = find_first_missing_step(steps, keywords)
    if first_missing:
        st.warning(f"⚠️ 최초 누락 감지: {first_missing}")
    else:
        st.success("✅ 모든 단계에서 필수 키워드가 유지되었습니다!")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("단계 수", f"{len(steps)}단계")
    c2.metric("총 지연 (ms)", f"{sum(s.duration_ms for s in steps):.0f} ms")
    c3.metric("입·출력 토큰", f"{sum(s.input_tokens for s in steps)} / {sum(s.output_tokens for s in steps)}")
    c4.metric("최초 누락 단계", first_missing.split(" (")[0] if first_missing else "없음 ✅")

    for s in steps:
        icon = {"ok": "✅", "warn": "⚠️", "fail": "❌"}.get(s.status, "•")
        label = f"{icon} Step {s.step_no} · {s.step_name} ({s.duration_ms:.0f} ms · {s.input_tokens}/{s.output_tokens} tok)"
        with st.expander(label, expanded=True):
            if s.keyword_hits:
                st.markdown(" ".join(f"{'🟢' if ok else '🔴'} `{kw}`" for kw, ok in s.keyword_hits.items()))
            for warn in s.policy_warnings:
                st.caption(f"⚠️ {warn}")
            st.code(s.output_text, language=None)

    st.subheader("🏁 최종 출력")
    st.markdown(final_output)


def main() -> None:
    st.set_page_config(page_title="Unit 04-11 Step 1 · 타임라인 렌더러", page_icon="🧭", layout="wide")
    st.title("🧭 Step 1 · StepRecord 타임라인 렌더러 ($0 UI 골격)")
    st.caption("체크박스를 껐다 켜며 상단 4열 지표와 최초 누락 단계 배너가 즉시 바뀌는지 확인하세요.")

    include_step3 = st.checkbox("3단계(35자 단톡방 요약) 포함", value=True, key="include_step3")
    active_steps = SAMPLE_STEPS if include_step3 else SAMPLE_STEPS[:2]
    render_timeline(active_steps, KEYWORDS, active_steps[-1].output_text)


if __name__ == "__main__":
    main()
