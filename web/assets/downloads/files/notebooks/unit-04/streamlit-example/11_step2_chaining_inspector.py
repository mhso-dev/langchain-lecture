"""Unit 04-11 Step 2: 실시간 3단계 프롬프트 체이닝 연결 인스펙터

실행: uv run streamlit run notebooks/unit-04/streamlit-example/11_step2_chaining_inspector.py
메모 입력창 · 보존 필수 키워드 · 3단계 요약 체크박스를 실제 OpenAI 3단계 체이닝과 연결해 실시간으로 추적합니다.
"""

import time
from typing import Dict, List

import streamlit as st

from langchain_lecture import load_course_env
from langchain_lecture.workflow_lab import (
    MODEL,
    StepRecord,
    check_keywords,
    check_policy_signals,
    find_first_missing_step,
    get_client,
    step1_extract,
    usage_tuple,
)

load_course_env()

DEFAULT_MEMO = (
    "이번 주말 '서울숲 SPRING 피크닉' 공지문을 써 주세요. 참가비 25,000원, "
    "'우천 시 야외 피크닉 취소 후 실내 볼링장 전환', 할인 코드 SPRING10 필수."
)
DEFAULT_KEYWORDS = "SPRING, 25,000원, SPRING10, 볼링장"


def _ask(instructions: str, text: str) -> tuple[str, float, tuple[int, int]]:
    t0 = time.perf_counter()
    resp = get_client().responses.create(model=MODEL, instructions=instructions, input=text, reasoning={"effort": "none"}, temperature=0.2)
    return resp.output_text.strip(), round((time.perf_counter() - t0) * 1000, 1), usage_tuple(resp)


def run_live_chaining(memo: str, keywords: List[str], include_step3: bool = True) -> Dict:
    """1단계 JSON 추출 → 2단계 정중한 공지문 → (선택) 3단계 35자 요약을 실행해 StepRecord로 기록합니다."""
    spec, ms1, u1 = step1_extract(memo)
    spec_json = spec.model_dump_json(indent=2)
    steps = [
        StepRecord(
            step_no=1,
            step_name="요구사항 추출 (responses.parse)",
            output_text=spec_json,
            duration_ms=ms1,
            input_tokens=u1["input_tokens"],
            output_tokens=u1["output_tokens"],
            keyword_hits=check_keywords(spec_json, keywords),
            policy_warnings=check_policy_signals(spec_json),
        )
    ]
    draft, ms2, u2 = _ask(
        "JSON 체크리스트의 모임명·참가비·우천 대안·할인 코드를 원문 그대로 담아 불릿 3개 이내 정중한 공지문을 써.",
        spec_json,
    )
    steps.append(
        StepRecord(
            step_no=2,
            step_name="정중한 공지문 작성",
            output_text=draft,
            duration_ms=ms2,
            input_tokens=u2[0],
            output_tokens=u2[1],
            keyword_hits=check_keywords(draft, keywords),
            policy_warnings=check_policy_signals(draft),
        )
    )
    if include_step3:
        short, ms3, u3 = _ask("아래 공지문을 단톡방 상단 배너용 35자 이내 한 줄로 아주 짧게 줄여 줘.", draft)
        steps.append(
            StepRecord(
                step_no=3,
                step_name="35자 단톡방 요약 (유실 테스트)",
                output_text=short,
                duration_ms=ms3,
                input_tokens=u3[0],
                output_tokens=u3[1],
                keyword_hits=check_keywords(short, keywords),
                policy_warnings=check_policy_signals(short),
            )
        )
    return {
        "steps": steps,
        "keywords": keywords,
        "final_output": steps[-1].output_text,
        "first_missing": find_first_missing_step(steps, keywords),
    }


def render_timeline(result: Dict) -> None:
    steps: List[StepRecord] = result["steps"]
    first_missing = result["first_missing"]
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
        with st.expander(
            f"✅ Step {s.step_no} · {s.step_name} ({s.duration_ms:.0f} ms · {s.input_tokens}/{s.output_tokens} tok)",
            expanded=True,
        ):
            if s.keyword_hits:
                st.markdown(" ".join(f"{'🟢' if ok else '🔴'} `{kw}`" for kw, ok in s.keyword_hits.items()))
            for warn in s.policy_warnings:
                st.caption(f"⚠️ {warn}")
            st.code(s.output_text, language=None)

    st.subheader("🏁 최종 출력")
    st.markdown(result["final_output"])


def main() -> None:
    st.set_page_config(page_title="Unit 04-11 Step 2 · 체이닝 인스펙터", page_icon="🧭", layout="wide")
    st.title("🧭 Step 2 · 실시간 3단계 프롬프트 체이닝 인스펙터")

    examples = {
        "서울숲 피크닉": (DEFAULT_MEMO, DEFAULT_KEYWORDS),
        "북촌 독서 모임": ("북촌 AUTUMN 독서 모임 회원들에게 참가비 15,000원, 신규 할인코드 AUTUMN5, 우천 시 한옥 마당 대신 실내 북카페 전환 안내를 공지해 주세요.",
                     "AUTUMN, 15,000원, AUTUMN5, 북카페"),
    }
    choice = st.selectbox("모임 예시", list(examples))
    note, tokens = examples[choice]
    memo = st.text_area("모임 원시 메모", value=note, height=90, key=f"memo_input_{choice}")
    kw_raw = st.text_input("보존 필수 키워드(쉼표 구분)", value=tokens, key=f"keywords_input_{choice}")
    keywords = [k.strip() for k in kw_raw.split(",") if k.strip()]
    include_step3 = st.checkbox("3단계(35자 단톡방 요약) 포함", value=True, key="include_step3")

    if st.button("🚀 체이닝 실행", type="primary", key="run_chain_btn"):
        with st.spinner("1단계 추출 → 2단계 공지 → 3단계 요약 실행 중..."):
            st.session_state["chain_result"] = run_live_chaining(memo, keywords, include_step3=include_step3)
            st.session_state["last_inputs"] = (memo, keywords, include_step3)

    if st.session_state.get("last_inputs") == (memo, keywords, include_step3):
        render_timeline(st.session_state["chain_result"])


if __name__ == "__main__":
    main()
