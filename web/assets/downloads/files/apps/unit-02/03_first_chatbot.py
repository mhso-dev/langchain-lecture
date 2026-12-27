"""Unit 02 · 13강 — OpenAI Responses API 첫 멀티턴 Streamlit 챗봇.

실행 (저장소 루트에서): uv run streamlit run apps/unit-02/03_first_chatbot.py
"""

import streamlit as st
from openai import OpenAI, OpenAIError

from langchain_lecture import load_course_env

load_course_env()  # 저장소 루트의 .env 파일에서 OPENAI_API_KEY를 불러옵니다.

st.set_page_config(page_title="Unit 02 · 첫 챗봇", page_icon="💬")

# 사이드바에서 고를 시스템 지시문(instructions) 프리셋
SYSTEM_PRESETS = {
    "친절한 AI 튜터": "당신은 LLM을 처음 배우는 학생을 돕는 친절한 AI 튜터입니다. 어려운 용어는 일상 비유로 쉽게 한국어로 설명하세요.",
    "간결한 실무 비서": "당신은 핵심만 정확하게 정리하는 실무 비서입니다. 불릿 포인트 3개 이내로 한국어로 답하세요.",
    "회의 일정 도우미": "당신은 팀 회의 일정을 정리하는 도우미입니다. 날짜·시간·장소 중 빠진 정보가 있으면 추측하지 말고 되물어 보세요.",
}


@st.cache_resource
def get_openai_client():
    """OpenAI 클라이언트를 한 번만 만들어 모든 Rerun에서 재사용합니다."""
    return OpenAI()


def build_api_input(messages):
    """미완료 질문·답변 쌍을 제외하고 API가 받는 role·content만 남깁니다."""
    return [{"role": m["role"], "content": m["content"]} for m in messages if not m.get("incomplete")]


# ① 세션 상태 초기화: 처음 접속했을 때 딱 한 번만 실행됩니다.
if "messages" not in st.session_state:
    st.session_state["messages"] = []       # 대화 기록
    st.session_state["api_call_count"] = 0  # 이 대화에서 API 응답을 받은 횟수
    st.session_state["total_tokens"] = 0    # 누적 토큰
    st.session_state["rerun_count"] = 0     # 스크립트 재실행 횟수

st.session_state["rerun_count"] += 1  # 이 파일이 1행부터 다시 실행될 때마다 +1

# ② 사이드바: 모델 설정과 실행 현황
with st.sidebar:
    st.title("⚙️ 챗봇 설정")
    model_name = st.selectbox("모델", ["gpt-6-luna", "gpt-6.2-sol"])
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.1)
    max_output_tokens = st.slider("최대 출력 토큰", 50, 1000, 400, 50)
    preset = st.selectbox("시스템 지시 프리셋", list(SYSTEM_PRESETS))
    instructions = st.text_area("시스템 지시문 (instructions)", SYSTEM_PRESETS[preset], height=120)
    # gpt-6-luna만 추론을 끄고(effort="none") temperature를 받습니다.
    # 상위 모델은 추론이 항상 켜져 있어 temperature를 함께 보내면 400 오류가 납니다.
    if model_name == "gpt-6-luna":
        sampling = {"reasoning": {"effort": "none"}, "temperature": temperature}
    else:
        sampling = {"reasoning": {"effort": "low"}}
        st.caption("이 모델은 추론 모드로 동작해 Temperature 값을 보내지 않습니다.")

    st.divider()
    st.metric("스크립트 Rerun", f"{st.session_state['rerun_count']}회")
    st.metric("API 호출 횟수", f"{st.session_state['api_call_count']}회")
    st.metric("누적 토큰", f"{st.session_state['total_tokens']:,}")
    if st.button("🔄 새 대화 시작", width="stretch"):
        st.session_state["messages"] = []
        st.session_state["api_call_count"] = 0
        st.session_state["total_tokens"] = 0
        st.rerun()

# ③ 메인 화면: 지금까지의 대화를 처음부터 다시 그립니다.
st.title("💬 첫 OpenAI 멀티턴 챗봇")
st.caption("질문 1회 전송 → 호출 1회 / 온도만 변경 → 여전히 1회. 사이드바에서 두 시점의 숫자를 확인하세요.")

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("warning"):
            st.warning(msg["warning"])

# ④ 새 메시지가 '제출된 그 Rerun'에서만 API를 호출합니다 (다음 Rerun에서 chat_input은 None).
if preset == "회의 일정 도우미":
    st.caption("새 대화 시작을 눌러 한 문장씩 비교하세요. 첫 답변의 장소가 다음 대화에 섞이지 않게 해 줍니다.")
    st.write("① 12월 3일 오후 3시 판교 회의실에서 열릴 회의 일정을 정리해 줘.")
    st.write("② 12월 3일 오후 3시 회의 일정을 정리해 줘.")

if prompt := st.chat_input("메시지를 입력하세요..."):
    user_msg = {"role": "user", "content": prompt}  # 아직 대화 기록에는 넣지 않습니다(호출 성공 후 한 쌍으로 저장).
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner("답변을 만들고 있어요..."):
                response = get_openai_client().responses.create(
                    model=model_name,
                    instructions=instructions,
                    input=build_api_input(st.session_state["messages"] + [user_msg]),
                    **sampling,
                    max_output_tokens=max_output_tokens,
                )
        except OpenAIError as error:
            # 호출이 실패하면 user 턴을 저장하지 않으므로, 답이 없는 '고립 user 턴'이 기록에 남지 않습니다(08강과 같은 원칙).
            st.error(f"API 호출에 실패해 이번 질문은 대화 기록에 저장하지 않았습니다. 다시 보내 주세요. ({type(error).__name__})")
            st.stop()
        st.markdown(response.output_text)

    # 답이 중간에 끊겼다면(status="incomplete") 사유(incomplete_details.reason)에 맞는 경고 문구를 함께 저장합니다.
    # 화면에는 잘린 답과 경고를 보여 주지만, 08강처럼 미완료 쌍을 다음 요청의 이력으로 보내지 않습니다.
    warning = None
    if response.status == "incomplete":
        reason = getattr(response.incomplete_details, "reason", None)
        if reason == "max_output_tokens":
            warning = "⚠️ 최대 출력 토큰에 도달해 답이 잘렸습니다. 사이드바에서 한도를 늘려 보세요."
        else:
            warning = f"⚠️ 답변이 완결되지 않았습니다(사유: {reason}). 한도를 늘려도 해결되지 않을 수 있으니 질문·지시문을 점검하세요."

    # 화면에는 잘린 답도 보존하되, 미완료 쌍의 양쪽에 표시해 다음 API 입력에서 함께 제외합니다.
    incomplete = response.status == "incomplete"
    user_msg["incomplete"] = incomplete
    st.session_state["messages"].extend([
        user_msg,
        {"role": "assistant", "content": response.output_text, "warning": warning, "incomplete": incomplete},
    ])
    st.session_state["api_call_count"] += 1
    st.session_state["total_tokens"] += response.usage.total_tokens
    st.rerun()  # 사이드바 숫자를 최신 값으로 바로 갱신
