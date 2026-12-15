"""Unit 02 · 미니 프로젝트 03 (학생용 스타터) — 페르소나 멀티턴 면접 코치 Streamlit 챗봇.

# TODO 빈칸 9곳을 직접 채운 뒤 아래 명령으로 브라우저에서 실행해 보세요:
    uv run streamlit run apps-student/mini-projects/mp03_interview_coach_starter.py
"""

from typing import Literal

import streamlit as st
from openai import OpenAI, OpenAIError
from pydantic import BaseModel, Field

from langchain_lecture import load_course_env

load_course_env()

INPUT_PRICE_PER_1M = 0.10
OUTPUT_PRICE_PER_1M = 0.50
USD_TO_KRW = 1400.0
DEFAULT_MODEL = "gpt-6-luna"

# TODO 1: 면접관 페르소나 3종("따뜻한 시니어 멘토", "날카로운 토스뱅크 테크리드", "임원 컬처핏 면접관")의 badge/tone/rule 딕셔너리를 완성하세요.
#   ① 채울 내용: PERSONA_PRESETS에 나머지 2종 페르소나 항목 추가
#   ② 입출력/계약: dict[str, dict[str, str]] (각 항목은 "badge", "tone", "rule" 3개 키 필수)
#   ③ 확인 기준: len(PERSONA_PRESETS) == 3 및 모든 항목에 badge/tone/rule 키 존재
PERSONA_PRESETS: dict[str, dict[str, str]] = {
    "따뜻한 시니어 멘토": {
        "badge": "🌱 따뜻한 시니어 멘토",
        "tone": "긴장을 풀어 주며 구체적 수치·경험을 부드럽게 이끌어 내는 시니어 멘토",
        "rule": "공감 1문장 + 핵심 꼬리질문 1개만 4문장 이내로 질문하세요.",
    },
    # [빈칸] 나머지 2개 페르소나("날카로운 토스뱅크 테크리드", "임원 컬처핏 면접관")를 직접 작성하세요.
}

JOB_ROLES = [
    "LLM·AI 엔지니어 (RAG · 에이전트)",
    "핀테크 백엔드 개발자 (Python · FastAPI)",
    "데이터·MLOps 엔지니어 (평가 · 파이프라인)",
]


# TODO 2: 면접 종료 시 responses.parse()로 발급할 FinalInterviewReport Pydantic 스키마를 점검·완성하세요.
#   ① 채울 내용: 8개 필수 필드 타입·범위(Field(ge=1, le=5)) 및 Literal 판정 단계 계약 유지·보강
#   ② 입출력/계약: BaseModel 서브클래스 (점수 3종 1~5 정수, hiring_stage Literal 4종, 리스트·문자열 필드)
#   ③ 확인 기준: FinalInterviewReport.model_fields에 8개 필수 필드 존재 및 범위 이탈 시 ValidationError 발생
class FinalInterviewReport(BaseModel):
    job_fit_score: int = Field(ge=1, le=5, description="직무 적합성 점수 (1~5)")
    evidence_specificity_score: int = Field(ge=1, le=5, description="근거 구체성 점수 (1~5)")
    logic_clarity_score: int = Field(ge=1, le=5, description="답변 논리성 점수 (1~5)")
    hiring_stage: Literal["강력 추천", "면접 통과", "보류(추가 검증)", "불합격 권고"] = Field(
        description="종합 채용 판정 단계"
    )
    strengths: list[str] = Field(default_factory=list, description="확인된 강점")
    improvements: list[str] = Field(default_factory=list, description="보완 포인트")
    model_answer_tip: str = Field(default="", description="모범 답변 코칭 팁")
    one_line_verdict: str = Field(default="", description="한 줄 종합 평결")


# TODO 3: 누적 입출력 토큰으로 예상 비용 (usd, krw) 튜플을 계산하는 함수를 구현하세요.
#   ① 채울 내용: INPUT_PRICE_PER_1M, OUTPUT_PRICE_PER_1M, USD_TO_KRW 상수로 비용 계산식 작성
#   ② 입출력/계약: (input_tokens: int, output_tokens: int) -> tuple[float, float] (usd >= 0.0, krw >= 0.0)
#   ③ 확인 기준: (1_000_000, 1_000_000) 입력 시 (0.6, 840.0)에 근접한 튜플 반환
def estimate_cost_usd_krw(input_tokens: int, output_tokens: int) -> tuple[float, float]:
    _ = (input_tokens, output_tokens)
    raise NotImplementedError("TODO 3: estimate_cost_usd_krw()의 (usd, krw) 비용 계산을 구현하세요.")


# TODO 4: 화면 전용 키를 제거하고 완료된 대화의 {"role", "content"}만 남기는 build_api_input()을 구현하세요.
#   ① 채울 내용: incomplete=True 항목 제외 및 각 메시지에서 "role", "content" 키만 추출
#   ② 입출력/계약: messages: list[dict] -> list[dict[str, str]]
#   ③ 확인 기준: 반환 각 dict의 set(item.keys()) == {"role", "content"} 및 미완료 턴 제외
def build_api_input(messages: list[dict]) -> list[dict[str, str]]:
    _ = messages
    raise NotImplementedError("TODO 4: build_api_input()의 API 페이로드 정제 로직을 구현하세요.")


# TODO 5: st.session_state에 7개 필수 키가 없을 때만 최초 1회 초기화하는 함수를 점검·완성하세요.
#   ① 채울 내용: messages, api_call_count, rerun_count, input_tokens, output_tokens, final_report, last_scored_turn_count 초기화
#   ② 입출력/계약: () -> None (Rerun 시 기존 대화·토큰 카운터를 덮어쓰지 않을 것)
#   ③ 확인 기준: 재호출(Rerun) 후에도 누적된 messages·api_call_count가 보존됨
def init_session_state() -> None:
    for key, val in {
        "messages": [],
        "api_call_count": 0,
        "rerun_count": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "final_report": None,
        "last_scored_turn_count": 0,
    }.items():
        if key not in st.session_state:
            st.session_state[key] = val


# TODO 6: @st.cache_resource를 붙여 OpenAI() 클라이언트를 Rerun 전반에서 재사용하세요.
#   ① 채울 내용: 함수 바로 위에 @st.cache_resource 데코레이터 추가
#   ② 입출력/계약: () -> OpenAI (동일 세션 내 클라이언트 인스턴스 재사용)
#   ③ 확인 기준: 연속 호출 시 동일 OpenAI 객체 참조 반환
def get_openai_client() -> OpenAI:
    return OpenAI()


def main() -> None:
    st.set_page_config(
        page_title="MP-03 (학생 스타터) · 페르소나 멀티턴 면접 코치",
        page_icon="🎯",
        layout="wide",
    )
    init_session_state()
    st.session_state["rerun_count"] += 1

    with st.sidebar:
        st.title("🎯 면접 코치 설정 (스타터)")
        persona_name = st.selectbox("면접관 페르소나", list(PERSONA_PRESETS), key="persona_select")
        job_role = st.selectbox("지원 직무", JOB_ROLES, key="role_select")
        temperature = st.slider("Temperature", 0.0, 0.8, 0.3, 0.1, key="temp_slider")
        st.divider()
        st.metric("스크립트 Rerun", f"{st.session_state['rerun_count']}회")
        st.metric("API 호출", f"{st.session_state['api_call_count']}회")
        try:
            est_usd, est_krw = estimate_cost_usd_krw(
                st.session_state["input_tokens"],
                st.session_state["output_tokens"],
            )
            st.metric("예상 API 비용", f"${est_usd:.6f} (약 {est_krw:.2f}원)")
        except NotImplementedError:
            st.metric("예상 API 비용", "$0.000000 (TODO 3 미구현)")

        # TODO 7: '🔄 새 면접 시작' 버튼 클릭 시 세션 상태를 초기화하고 st.rerun()을 호출하세요.
        #   ① 채울 내용: messages, api_call_count, input/output_tokens, final_report, last_scored_turn_count 초기화 + st.rerun()
        #   ② 입출력/계약: 버튼 클릭 시 대화·성적표가 깨끗이 비워지고 UI 즉시 갱신
        #   ③ 확인 기준: 초기화 후 messages == [] 및 api_call_count == 0
        if st.button("🔄 새 면접 시작", key="btn_reset_interview", width="stretch"):
            st.info("TODO 7: 세션 상태 초기화 및 st.rerun()을 구현하세요.")

    st.title("🎯 페르소나 멀티턴 면접 코치 (학생 스타터)")
    st.caption(f"선택된 직무: {job_role} | 면접관: {persona_name} | Temperature: {temperature}")

    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # TODO 8: st.chat_input() 블록 안에서만 client.responses.create()를 호출해 중복 과금을 차단하세요.
    #   ① 채울 내용: build_api_input() 호출 → client.responses.create(model=DEFAULT_MODEL, ...) → 성공 후에만 세션·토큰 누적
    #   ② 입출력/계약: 사이드바 위젯 변경(Rerun) 시 API 미호출, 성공 시 user/assistant 쌍과 usage 토큰 누적
    #   ③ 확인 기준: 위젯 조작 시 api_call_count 불변, 질문 제출 시 +1 증가
    if prompt := st.chat_input("면접관에게 답변을 입력하세요..."):
        try:
            _client = get_openai_client()
            _payload = build_api_input(st.session_state["messages"] + [{"role": "user", "content": prompt}])
            _ = (_client, _payload)
            st.warning("TODO 8: responses.create() 호출과 session_state 업데이트를 완성하세요.")
        except NotImplementedError as err:
            st.warning(f"⏸️ [미구현] {err}")
        except OpenAIError as error:
            st.error(f"API 오류: {type(error).__name__}")

    user_turns = sum(1 for m in st.session_state["messages"] if m["role"] == "user" and not m.get("incomplete"))

    # TODO 9: 1턴 이상일 때만 성적표 발행 버튼을 활성화하고 동일 턴 재클릭 시 기존 성적표를 재사용하세요.
    #   ① 채울 내용: 새 답변이 추가된 경우에만 client.responses.parse(..., text_format=FinalInterviewReport) 호출 및 카드 렌더링
    #   ② 입출력/계약: disabled=(user_turns < 1), 중복 클릭 시 API 재호출 0회, 발행 성공 시 final_report·last_scored_turn_count 저장
    #   ③ 확인 기준: 0턴 시 버튼 비활성화, 1턴+ 발행 후 재클릭 시 기존 성적표 재사용 안내 출력
    st.divider()
    if st.button(
        "📊 면접 종료 및 종합 성적표 발행",
        key="btn_finish_interview",
        type="primary",
        disabled=(user_turns < 1),
    ):
        if (
            st.session_state["final_report"] is not None
            and st.session_state["last_scored_turn_count"] == user_turns
        ):
            st.info("이미 채점된 성적표를 재사용합니다. 새 답변을 추가한 뒤 다시 발행하세요.")
        else:
            st.info("TODO 9 (필수): client.responses.parse(..., text_format=FinalInterviewReport) 호출 후 카드를 렌더링하세요.")
    if user_turns < 1:
        st.caption("먼저 최소 1턴 이상 면접 답변을 주고받으면 성적표 발행 버튼이 활성화됩니다.")


if __name__ == "__main__":
    main()
