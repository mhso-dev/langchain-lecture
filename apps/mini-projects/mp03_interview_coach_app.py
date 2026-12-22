"""Unit 02 · 미니 프로젝트 03 (완성본) — 페르소나 멀티턴 면접 코치 Streamlit 챗봇.

실행 (저장소 루트에서):
    uv run streamlit run apps/mini-projects/mp03_interview_coach_app.py
"""

from typing import Literal

import streamlit as st
from openai import OpenAI, OpenAIError
from pydantic import BaseModel, Field, field_validator

from langchain_lecture import load_course_env

load_course_env()

# gpt-6-luna 예시 단가 (100만 토큰당 입력 $0.10 / 출력 $0.50, 환율 1,400원 기준)
INPUT_PRICE_PER_1M = 0.10
OUTPUT_PRICE_PER_1M = 0.50
USD_TO_KRW = 1400.0
DEFAULT_MODEL = "gpt-6-luna"

PERSONA_PRESETS: dict[str, dict[str, str]] = {
    "따뜻한 시니어 멘토": {
        "badge": "🌱 따뜻한 시니어 멘토",
        "tone": "지원자의 긴장을 풀어 주며 좋은 점을 먼저 짚은 뒤, 구체적인 수치·트러블슈팅 경험을 부드럽게 이끌어 내는 시니어 개발자 멘토",
        "rule": "항상 공감 한 문장으로 시작한 뒤, 핵심 꼬리질문을 정확히 1개만 한국어로 질문하세요. 4문장 이내로 간결하게 답하세요.",
    },
    "날카로운 토스뱅크 테크리드": {
        "badge": "⚡ 날카로운 토스뱅크 테크리드",
        "tone": "장애 대응, 지연 시간(p95), 동시성·트랜잭션 안전성, 비용 최적화 근거를 집요하게 검증하는 핀테크 테크리드",
        "rule": "추상적인 표현('열심히', '최적화했다')을 발견하면 즉시 수치와 대안 비교 근거를 묻는 날카로운 꼬리질문을 1개만 던지세요. 4문장 이내로 답하세요.",
    },
    "임원 컬처핏 면접관": {
        "badge": "🏛️ 임원 컬처핏 면접관",
        "tone": "문제 정의력, 팀 내 갈등 조율, 고객 가치 우선순위, 실패로부터의 학습 태도를 평가하는 핀테크 임원 면접관",
        "rule": "기술 용어 나열보다 의사결정 기준과 팀 협업 맥락을 파고드는 질문 1개를 정중하지만 단호하게 던지세요. 4문장 이내로 답하세요.",
    },
}

JOB_ROLES = [
    "LLM·AI 엔지니어 (RAG · 에이전트)",
    "핀테크 백엔드 개발자 (Python · FastAPI)",
    "데이터·MLOps 엔지니어 (평가 · 파이프라인)",
]


class FinalInterviewReport(BaseModel):
    """면접 종료 시 responses.parse()로 발급하는 종합 성적표 스키마."""

    job_fit_score: int = Field(ge=1, le=5, description="지원 직무 적합성 점수 (1~5 정수)")
    evidence_specificity_score: int = Field(ge=1, le=5, description="답변의 수치·사례 구체성 점수 (1~5 정수)")
    logic_clarity_score: int = Field(ge=1, le=5, description="질문 의도 파악 및 답변 논리성 점수 (1~5 정수)")
    hiring_stage: Literal["강력 추천", "면접 통과", "보류(추가 검증)", "불합격 권고"] = Field(
        description="종합 채용 판정 단계"
    )
    strengths: list[str] = Field(min_length=1, max_length=3, description="면접 대화에서 확인된 구체적 강점 1~3개")
    improvements: list[str] = Field(min_length=1, max_length=3, description="보완이 필요한 약점·리스크 1~3개")
    model_answer_tip: str = Field(description="가장 아쉬웠던 답변을 실전 수준으로 끌어올리는 2문장 코칭 팁")
    one_line_verdict: str = Field(description="채용 위원회 공유용 한 줄 종합 평결")

    @field_validator("strengths", "improvements", mode="after")
    @classmethod
    def strip_items(cls, items: list[str]) -> list[str]:
        cleaned = [item.strip() for item in items if item and item.strip()]
        if not cleaned:
            raise ValueError("강점·보완점 목록은 최소 1개 이상의 비어 있지 않은 문장이 필요합니다.")
        return cleaned

    @property
    def average_score(self) -> float:
        return round(
            (self.job_fit_score + self.evidence_specificity_score + self.logic_clarity_score) / 3,
            2,
        )


def estimate_cost_usd_krw(input_tokens: int, output_tokens: int) -> tuple[float, float]:
    """누적 입출력 토큰으로 예상 API 비용(USD, KRW)을 계산합니다."""
    usd = (input_tokens * INPUT_PRICE_PER_1M + output_tokens * OUTPUT_PRICE_PER_1M) / 1_000_000
    return usd, usd * USD_TO_KRW


def build_interview_instructions(persona_name: str, job_role: str) -> str:
    """선택한 페르소나와 지원 직무를 결합해 면접관 시스템 지시문을 만듭니다."""
    preset = PERSONA_PRESETS[persona_name]
    return (
        f"당신은 '{job_role}' 포지션 채용을 담당하는 [{persona_name}]입니다.\n"
        f"- 페르소나 성향: {preset['tone']}\n"
        f"- 진행 규칙: {preset['rule']}\n"
        "- 금지 사항: 지원자가 말하지 않은 경력을 지어내지 말고, 한 번에 질문 2개 이상을 쏟아내지 마세요."
    )


def build_api_input(messages: list[dict]) -> list[dict[str, str]]:
    """화면 전용 키(persona, warning, incomplete)를 제거하고 API 표준 role·content만 남깁니다."""
    return [
        {"role": m["role"], "content": m["content"]}
        for m in messages
        if not m.get("incomplete")
    ]


def init_session_state() -> None:
    """세션 최초 진입 시 필요한 상태 키만 한 번 초기화합니다."""
    defaults = {
        "messages": [],
        "api_call_count": 0,
        "rerun_count": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "final_report": None,
        "last_scored_turn_count": 0,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def reset_interview_session() -> None:
    """대화 기록, 성적표 캐시, API 호출·토큰 집계를 새 면접 상태로 초기화합니다."""
    st.session_state["messages"] = []
    st.session_state["api_call_count"] = 0
    st.session_state["input_tokens"] = 0
    st.session_state["output_tokens"] = 0
    st.session_state["final_report"] = None
    st.session_state["last_scored_turn_count"] = 0


@st.cache_resource
def get_openai_client() -> OpenAI:
    """OpenAI SDK 클라이언트를 세션·재실행 전반에서 1회만 생성해 재사용합니다."""
    return OpenAI()


def build_sampling_kwargs(model_name: str, temperature: float) -> dict:
    """gpt-6-luna에서만 effort='none'과 temperature를 함께 전달하도록 분기합니다."""
    if model_name == "gpt-6-luna":
        return {"reasoning": {"effort": "none"}, "temperature": temperature}
    return {"reasoning": {"effort": "low"}}


def format_transcript(messages: list[dict]) -> str:
    """종합 성적표 채점용으로 면접 대화록을 읽기 좋은 문자열로 정리합니다."""
    lines: list[str] = []
    for idx, msg in enumerate(build_api_input(messages), start=1):
        speaker = "지원자" if msg["role"] == "user" else "면접관"
        lines.append(f"[{idx}] {speaker}: {msg['content']}")
    return "\n".join(lines)


def render_scorecard(report: FinalInterviewReport) -> None:
    """발행된 FinalInterviewReport를 Streamlit 카드 레이아웃으로 렌더링합니다."""
    st.subheader("📊 면접 종합 성적표")
    stage_colors = {
        "강력 추천": "green",
        "면접 통과": "blue",
        "보류(추가 검증)": "orange",
        "불합격 권고": "red",
    }
    color = stage_colors.get(report.hiring_stage, "gray")
    st.markdown(f"### 최종 판정: :{color}[**{report.hiring_stage}**] · 평균 **{report.average_score:.2f} / 5.00**")
    st.info(f"💬 **한 줄 평결**: {report.one_line_verdict}")

    c1, c2, c3 = st.columns(3)
    c1.metric("직무 적합성", f"{report.job_fit_score} / 5")
    c2.metric("근거 구체성", f"{report.evidence_specificity_score} / 5")
    c3.metric("답변 논리성", f"{report.logic_clarity_score} / 5")

    left, right = st.columns(2)
    with left:
        st.markdown("#### ✅ 확인된 강점")
        for item in report.strengths:
            st.markdown(f"- {item}")
    with right:
        st.markdown("#### ⚠️ 보완 포인트")
        for item in report.improvements:
            st.markdown(f"- {item}")

    st.success(f"💡 **실전 모범 답변 코칭 팁**: {report.model_answer_tip}")


def main() -> None:
    st.set_page_config(
        page_title="MP-03 · 페르소나 멀티턴 면접 코치",
        page_icon="🎯",
        layout="wide",
    )
    init_session_state()
    st.session_state["rerun_count"] += 1

    # ① 사이드바: 면접관 페르소나, 직무, 모델 설정, 과금 감시 지표, 초기화 버튼
    with st.sidebar:
        st.title("🎯 면접 코치 설정")
        persona_name = st.selectbox(
            "면접관 페르소나",
            list(PERSONA_PRESETS),
            key="persona_select",
        )
        job_role = st.selectbox(
            "지원 직무",
            JOB_ROLES,
            key="role_select",
        )
        model_name = st.selectbox(
            "모델",
            [DEFAULT_MODEL, "gpt-6.2-sol"],
            key="model_select",
        )
        temperature = st.slider(
            "면접관 말투 다양성 (Temperature)",
            min_value=0.0,
            max_value=0.8,
            value=0.3,
            step=0.1,
            key="temp_slider",
        )
        max_output_tokens = st.slider(
            "면접관 최대 출력 토큰",
            min_value=120,
            max_value=600,
            value=260,
            step=20,
            key="max_tokens_slider",
        )

        st.caption(f"현재 면접관: **{PERSONA_PRESETS[persona_name]['badge']}**")
        if model_name != DEFAULT_MODEL:
            st.caption("상위 추론 모델은 Temperature를 보내지 않고 effort='low'로 동작합니다.")

        st.divider()
        user_turns = sum(1 for m in st.session_state["messages"] if m["role"] == "user" and not m.get("incomplete"))
        total_tokens = st.session_state["input_tokens"] + st.session_state["output_tokens"]
        est_usd, est_krw = estimate_cost_usd_krw(
            st.session_state["input_tokens"],
            st.session_state["output_tokens"],
        )

        m1, m2 = st.columns(2)
        m1.metric("스크립트 Rerun", f"{st.session_state['rerun_count']}회")
        m2.metric("API 호출", f"{st.session_state['api_call_count']}회")
        st.metric("진행한 답변 턴", f"{user_turns}턴 (권장 3~5턴)")
        st.metric("누적 토큰", f"{total_tokens:,}")
        st.metric("예상 API 비용", f"${est_usd:.6f} (약 {est_krw:.2f}원)")

        st.divider()
        if st.button("🔄 새 면접 시작", key="btn_reset_interview", width="stretch"):
            reset_interview_session()
            st.rerun()

    # ② 메인 영역: 헤더 & 대화 말풍선 다시 그리기
    st.title("🎯 페르소나 멀티턴 면접 코치")
    st.caption(
        "사이드바에서 면접관 페르소나와 직무를 고르고 3~5턴 실전 모의 면접을 진행하세요. "
        "위젯만 변경해도 중복 API 호출이 발생하지 않습니다."
    )

    if not st.session_state["messages"]:
        st.info(
            f"👋 **[{persona_name}]** 면접실에 입장했습니다. "
            f"아래 입력창에 지원 동기나 대표 프로젝트 경험을 2~3문장으로 소개하며 **{job_role}** 면접을 시작해 보세요!"
        )

    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant" and msg.get("persona"):
                st.caption(PERSONA_PRESETS.get(msg["persona"], {}).get("badge", msg["persona"]))
            st.markdown(msg["content"])
            if msg.get("warning"):
                st.warning(msg["warning"])

    if not st.session_state["messages"]:
        st.caption("두 답변 사이에 ‘새 면접 시작’을 누르세요. 직접 쓸 때는 ‘슬라이더를 두 번 바꿔도 질문 한 건에 호출 한 번을 유지했습니다’처럼 13강의 결과를 써도 됩니다.")
        st.write("① 열심히 개발했습니다.")
        st.write("② BM25+Vector RRF를 적용해 평가셋 100건 기준 Hit@5를 62%에서 89%로 높였습니다.")

    # ③ 1회성 입력 관문: 사용자가 답변을 제출한 Rerun에서만 responses.create() 호출!
    if prompt := st.chat_input("면접관에게 답변을 입력하세요... (예: RAG 지연 시간을 1.8초에서 0.4초로 줄였습니다)"):
        user_msg: dict = {"role": "user", "content": prompt}
        with st.chat_message("user"):
            st.markdown(prompt)

        instructions = build_interview_instructions(persona_name, job_role)
        sampling = build_sampling_kwargs(model_name, temperature)

        with st.chat_message("assistant"):
            st.caption(PERSONA_PRESETS[persona_name]["badge"])
            try:
                with st.spinner("면접관이 답변을 검토하고 꼬리질문을 준비 중입니다..."):
                    response = get_openai_client().responses.create(
                        model=model_name,
                        instructions=instructions,
                        input=build_api_input(st.session_state["messages"] + [user_msg]),
                        **sampling,
                        max_output_tokens=max_output_tokens,
                    )
            except OpenAIError as error:
                st.error(f"API 호출에 실패해 이번 답변은 대화 기록에 저장하지 않았습니다. ({type(error).__name__})")
                st.stop()
            st.markdown(response.output_text)

        incomplete = response.status == "incomplete"
        warning = (
            "⚠️ 최대 출력 토큰에 도달해 면접관 답변이 잘렸습니다. 사이드바에서 한도를 늘려 보세요."
            if incomplete
            else None
        )
        user_msg["incomplete"] = incomplete
        st.session_state["messages"].extend(
            [
                user_msg,
                {
                    "role": "assistant",
                    "content": response.output_text,
                    "persona": persona_name,
                    "warning": warning,
                    "incomplete": incomplete,
                },
            ]
        )
        st.session_state["api_call_count"] += 1
        st.session_state["input_tokens"] += response.usage.input_tokens
        st.session_state["output_tokens"] += response.usage.output_tokens
        # 새 대화가 추가되면 이전 성적표 캐시와 채점 턴 기준을 무효화합니다.
        st.session_state["final_report"] = None
        st.session_state["last_scored_turn_count"] = 0
        st.rerun()

    # ④ 면접 종료 & 종합 성적표 발행 (responses.parse + session_state 캐싱 및 재클릭 중복 과금 차단)
    st.divider()
    col_btn, col_hint = st.columns([2, 3])
    with col_btn:
        finish_clicked = st.button(
            "📊 면접 종료 및 종합 성적표 발행",
            key="btn_finish_interview",
            type="primary",
            disabled=(user_turns < 1),
            width="stretch",
        )
    with col_hint:
        if user_turns < 1:
            st.caption("먼저 최소 1턴 이상 면접 답변을 주고받으면 성적표 발행 버튼이 활성화됩니다.")
        elif user_turns < 3:
            st.caption(f"현재 {user_turns}턴 완료 · 지금도 발행할 수 있지만 3~5턴 진행 후 발행하면 더 정밀합니다.")
        else:
            st.caption(f"현재 {user_turns}턴 완료 · 충분한 대화가 쌓였습니다. 버튼을 눌러 구조화 성적표를 발행하세요.")

    if finish_clicked:
        if (
            st.session_state["final_report"] is not None
            and st.session_state["last_scored_turn_count"] == user_turns
        ):
            st.info(
                f"ℹ️ 현재 대화 이력({user_turns}턴)으로 이미 채점된 종합 성적표를 재사용합니다. "
                "추가 답변을 입력한 뒤 다시 발행하면 새로 채점됩니다."
            )
        else:
            transcript = format_transcript(st.session_state["messages"])
            eval_instructions = (
                f"당신은 '{job_role}' 채용 위원회 수석 면접 평가관입니다. "
                "후한 점수 편향(Lenient Bias)을 경계하세요. 추상적 미사여구만 있으면 2~3점, "
                "구체적 수치·장애 대응·트레이드오프 근거가 명확하면 4~5점을 부여하세요. "
                "반드시 아래 대화록에 실제로 등장한 내용만 근거로 평가하고 지어내지 마세요."
            )
            try:
                with st.spinner("responses.parse()로 종합 성적표를 구조화 채점 중입니다..."):
                    parsed_resp = get_openai_client().responses.parse(
                        model=model_name,
                        instructions=eval_instructions,
                        input=f"[지원 직무] {job_role}\n[면접관 페르소나] {persona_name}\n\n[면접 대화록]\n{transcript}",
                        text_format=FinalInterviewReport,
                        **build_sampling_kwargs(model_name, 0.0),
                        max_output_tokens=700,
                    )
            except OpenAIError as error:
                st.error(f"성적표 생성 중 API 오류가 발생했습니다. ({type(error).__name__})")
                st.stop()

            if parsed_resp.status == "completed" and parsed_resp.output_parsed is not None:
                st.session_state["final_report"] = parsed_resp.output_parsed
                st.session_state["last_scored_turn_count"] = user_turns
                st.session_state["api_call_count"] += 1
                st.session_state["input_tokens"] += parsed_resp.usage.input_tokens
                st.session_state["output_tokens"] += parsed_resp.usage.output_tokens
                st.rerun()
            else:
                st.warning("성적표 구조화 파싱이 완료되지 않았습니다. 잠시 후 다시 시도해 주세요.")

    if st.session_state["final_report"] is not None:
        render_scorecard(st.session_state["final_report"])


if __name__ == "__main__":
    main()
