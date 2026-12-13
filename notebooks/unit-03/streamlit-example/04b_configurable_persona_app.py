"""Unit 03 · 04b강 — 위젯 값으로 런타임 설정(RunnableConfig)을 바꾸는 북카페 추천 앱.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-03/streamlit-example/04b_configurable_persona_app.py
"""

import json
import os

import streamlit as st
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import ConfigurableField
from langchain_openai import ChatOpenAI

from langchain_lecture import load_course_env

load_course_env()
os.environ.setdefault("LANGSMITH_TRACING", "false")


@st.cache_resource
def get_persona_chain():
    """프롬프트 페르소나(audience)와 온도(llm_temperature) 스위치가 열린 체인을 1번만 조립합니다."""
    configurable_llm = ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0.0, max_tokens=200).configurable_fields(
        temperature=ConfigurableField(id="llm_temperature", name="창의성 온도")
    )
    general_prompt = ChatPromptTemplate.from_messages([
        ("system", "당신은 동네 북카페 큐레이터입니다. 책 1권을 1~2문장으로 추천하세요."),
        ("human", "{request}"),
    ])
    kids_prompt = ChatPromptTemplate.from_messages([
        ("system", "당신은 어린이 도서 코너 선생님입니다. 초등학생이 이해할 쉬운 말과 이모지 1개로 그림책 1권을 2문장 이내로 추천하세요."),
        ("human", "{request}"),
    ])
    vip_prompt = ChatPromptTemplate.from_messages([
        ("system", "당신은 프리미엄 멤버십 전담 북 컨시어지입니다. 격식 있는 존댓말로 소장 가치 높은 양장본 1권을 2문장 이내로 추천하세요."),
        ("human", "{request}"),
    ])
    prompt_slot = general_prompt.configurable_alternatives(
        ConfigurableField(id="audience"),
        default_key="general",
        kids=kids_prompt,
        vip=vip_prompt,
    )
    return prompt_slot | configurable_llm | StrOutputParser()


def main():
    st.set_page_config(page_title="04b강 · RunnableConfig 배선", page_icon="📚", layout="wide")
    persona_chain = get_persona_chain()

    with st.sidebar:
        st.title("🎛️ 런타임 설정")
        tone = st.selectbox("추천 톤", ["general", "kids", "vip"], key="tone")
        creativity = st.slider("창의성", 0.0, 1.0, 0.3, 0.1, key="creativity")

    # 사이드바 위젯 값을 RunnableConfig 딕셔너리에 1:1로 배선합니다 (초기 렌더링 $0).
    config = {
        "tags": ["streamlit", tone],
        "configurable": {"audience": tone, "llm_temperature": creativity},
    }
    st.session_state["current_config"] = config

    st.title("📚 북카페 런타임 페르소나 추천기")
    st.caption("체인을 다시 조립하지 않고 config 딕셔너리만 바꿔 프롬프트와 온도를 전환합니다.")
    st.subheader("현재 조립된 RunnableConfig 미리보기 (API 호출 전 · $0)")
    st.code(json.dumps(config, ensure_ascii=False, indent=2), language="json")

    user_msg = st.chat_input("어떤 책을 찾으세요? (예: 공룡이 나오는 재미있는 책 있어요?)")
    if not user_msg and st.button("📚 예시 질문으로 실행", key="run_sample"):
        user_msg = "겨울방학에 읽을 따뜻한 책을 추천해 주세요."

    if user_msg:
        answer = persona_chain.invoke({"request": user_msg}, config=config)
        formatted = f"[{tone} · 창의성 {creativity}] {answer}"
        st.session_state["last_answer"] = formatted
        with st.chat_message("user"):
            st.markdown(user_msg)
        with st.chat_message("assistant"):
            st.markdown(formatted)


if __name__ == "__main__":
    main()
