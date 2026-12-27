"""Unit 02 · 13강 Step 2 — OpenAI Responses API 완성 멀티턴 Streamlit 챗봇.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-02/streamlit-example/13_step2_responses_chatbot.py
"""

import streamlit as st
from openai import OpenAI, OpenAIError

from langchain_lecture import load_course_env

load_course_env()  # 저장소 루트의 .env 파일에서 OPENAI_API_KEY를 불러옵니다.

st.set_page_config(page_title="13강 Step 2 · 첫 OpenAI 멀티턴 챗봇", page_icon="💬")

SYSTEM_PRESETS = {
    "친절한 AI 튜터": "당신은 LLM을 처음 배우는 학생을 돕는 친절한 AI 튜터입니다. 어려운 용어는 일상 비유로 쉽게 한국어로 설명하세요.",
    "간결한 실무 비서": "당신은 핵심만 정확하게 정리하는 실무 비서입니다. 불릿 포인트 3개 이내로 한국어로 답하세요.",
    "회의 일정 도우미": "당신은 팀 회의 일정을 정리하는 도우미입니다. 날짜·시간·장소 중 빠진 정보가 있으면 추측하지 말고 되물어 보세요.",
}


@st.cache_resource
def get_openai_client() -> OpenAI:
    """OpenAI 클라이언트를 한 번만 만들어 모든 Rerun에서 재사용합니다."""
    return OpenAI()


def build_api_input(messages: list[dict]) -> list[dict[str, str]]:
    """완료되지 않았거나 본문이 빈 턴을 빼고 role·content만 남깁니다."""
    return [
        {"role": m["role"], "content": m["content"]}
        for m in messages
        if not m.get("incomplete") and str(m.get("content", "")).strip()
    ]


# ① 세션 상태 초기화: 처음 접속했을 때 딱 한 번만 실행됩니다.
if "messages" not in st.session_state:
    st.session_state["messages"] = []
    st.session_state["api_call_count"] = 0
    st.session_state["total_tokens"] = 0
    st.session_state["rerun_count"] = 0

st.session_state["rerun_count"] += 1  # 파일이 1행부터 다시 실행될 때마다 +1

# ② 사이드바: 모델 설정과 실행 현황 지표 3종
with st.sidebar:
    st.title("⚙️ 챗봇 설정")
    model_name = st.selectbox("모델", ["gpt-6-luna", "gpt-6.2-sol"], key="model_select")
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.1, key="temp_slider")
    max_output_tokens = st.slider("최대 출력 토큰", 50, 1000, 400, 50, key="max_tokens_slider")
    preset = st.selectbox("시스템 지시 프리셋", list(SYSTEM_PRESETS), key="preset_select")
    instructions = st.text_area("시스템 지시문 (instructions)", SYSTEM_PRESETS[preset], height=120)
    # gpt-6-luna만 추론을 끄고(effort="none") temperature를 받습니다.
    # 상위 모델은 추론이 항상 켜져 있어 temperature를 함께 보내면 400 오류가 납니다.
    if model_name == "gpt-6-luna":
        sampling = {"reasoning": {"effort": "none"}, "temperature": temperature}
    else:
        sampling = {"reasoning": {"effort": "low"}}
        st.caption("이 모델은 추론 모드로 동작해 Temperature 값을 보내지 않습니다.")

    st.divider()
    st.metric("스크립트 Rerun 횟수", f"{st.session_state['rerun_count']}회")
    st.metric("API 호출 횟수", f"{st.session_state['api_call_count']}회")
    st.metric("누적 토큰", f"{st.session_state['total_tokens']:,}")
    if st.button("🔄 새 대화 시작", key="btn_reset_chat", width="stretch"):
        st.session_state["messages"] = []
        st.session_state["api_call_count"] = 0
        st.session_state["total_tokens"] = 0
        st.rerun()

# ③ 메인 화면: 지금까지의 대화를 처음부터 다시 그립니다.
st.title("💬 Step 2. 첫 OpenAI 멀티턴 챗봇")
st.caption("질문 1회 전송 → 호출 1회 / Temperature 슬라이더만 변경 → 여전히 1회. 사이드바 지표를 비교하세요.")

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("warning"):
            st.warning(msg["warning"])

# ④ 새 메시지가 '제출된 그 Rerun'에서만 Responses API를 호출합니다 (다음 Rerun에서 chat_input은 None).
if preset == "회의 일정 도우미":
    st.caption("새 대화 시작을 눌러 한 문장씩 비교하세요. 첫 답변의 장소가 다음 대화에 섞이지 않게 해 줍니다.")
    st.write("① 12월 3일 오후 3시 판교 회의실에서 열릴 회의 일정을 정리해 줘.")
    st.write("② 12월 3일 오후 3시 회의 일정을 정리해 줘.")

if prompt := st.chat_input("메시지를 입력하세요..."):
    user_msg: dict = {"role": "user", "content": prompt}  # 호출 성공 후 답변과 한 쌍으로 저장합니다.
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
            # 실패 시 고립 user 턴을 기록에 남기지 않고 안내 후 중단합니다.
            st.error(f"API 호출에 실패해 이번 질문은 대화 기록에 저장하지 않았습니다. ({type(error).__name__})")
            st.stop()
        text = (response.output_text or "").strip()
        is_completed = response.status == "completed" and bool(text)
        if text:
            st.markdown(text)
        else:
            st.warning("응답 본문이 비어 있어 다음 API 요청에서 제외합니다.")

    warning = None
    if response.status == "incomplete":
        reason = getattr(response.incomplete_details, "reason", None)
        if reason == "max_output_tokens":
            warning = "⚠️ 최대 출력 토큰에 도달해 답이 잘렸습니다. 사이드바에서 한도를 늘려 보세요."
        else:
            warning = f"⚠️ 답변이 완결되지 않았습니다(사유: {reason}). 질문·지시문을 점검해 주세요."
    elif response.status != "completed":
        warning = f"⚠️ 답변이 완료되지 않았습니다(상태: {response.status}). 다음 요청에서 제외합니다."
    elif not text:
        warning = "⚠️ 빈 응답이 반환되었습니다. 다음 요청에서 제외합니다."

    if is_completed:
        # status가 completed이고 본문이 있을 때만 정상 턴으로 누적합니다.
        st.session_state["messages"].extend([
            user_msg,
            {"role": "assistant", "content": text, "warning": None, "incomplete": False},
        ])
    else:
        user_msg["incomplete"] = True
        st.session_state["messages"].extend([
            user_msg,
            {
                "role": "assistant",
                "content": text or "(빈 응답)",
                "warning": warning,
                "incomplete": True,
            },
        ])
    st.session_state["api_call_count"] += 1
    if response.usage is not None:
        st.session_state["total_tokens"] += response.usage.total_tokens
    st.rerun()  # 사이드바 숫자를 최신 값으로 바로 갱신
