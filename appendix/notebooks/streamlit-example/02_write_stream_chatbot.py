"""부록 A-02 · st.write_stream 실시간 토큰 스트리밍 & st.session_state 답변 보존 챗봇

실행 (부록 격리 워크스페이스에서):
    cd appendix && uv run streamlit run notebooks/streamlit-example/02_write_stream_chatbot.py

실행 (저장소 루트에서):
    uv run streamlit run appendix/notebooks/streamlit-example/02_write_stream_chatbot.py

사이드바에서 무키/오프라인 모드(📚 샘플 스트림 재생 ($0))와 실시간 OpenAI 모드(⚡ 실시간 gpt-6-luna 스트리밍)를 전환하며,
full_answer = st.write_stream(token_generator)의 반환 문자열을 st.session_state["messages"]에 저장해
다음 Rerun(슬라이더 조작 등)에서도 직전 답변이 증발하지 않음을 직접 확인합니다.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Iterator

import streamlit as st
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

for _parent in Path(__file__).resolve().parents:
    if (_parent / ".env").exists():
        load_dotenv(_parent / ".env")
        break

st.set_page_config(page_title="부록 A-02 · st.write_stream 스트리밍 챗봇", page_icon="⚡")

SAMPLE_ANSWERS = {
    "비밀번호": "새벽배송 공동현관 비밀번호는 배송 완료 직후 암호화 파기되며, 출입 목적 외에는 절대 열람·저장되지 않습니다.",
    "해동": "냉동식품 해동 사고는 수령 알림 후 24시간 이내 사진 접수 시 100% 즉시 환불되며, 5만 원 초과 건은 매니저 승인 대기열로 전환됩니다.",
}
DEFAULT_SAMPLE = "프레시마켓 새벽배송 보냉백은 다음 주문 시 문 앞에 두시면 배송 매니저가 무상으로 자동 회수합니다."


def sample_token_generator(question: str, delay_sec: float = 0.0) -> Iterator[str]:
    """API 키 없이도($0) st.write_stream 타자기 출력과 문자열 합산 반환을 재현합니다."""
    matched = next((ans for key, ans in SAMPLE_ANSWERS.items() if key in question), DEFAULT_SAMPLE)
    reply = f"[샘플 스트림] `{question}` 안내: {matched}"
    for idx, word in enumerate(reply.split(" ")):
        if delay_sec > 0:
            time.sleep(delay_sec)
        yield word if idx == 0 else f" {word}"


def live_openai_generator(question: str) -> Iterator[str]:
    """LCEL sync_chain.stream()에서 빈 조각을 걸러 내며 실시간 토큰을 yield 합니다."""
    chain = (
        ChatPromptTemplate.from_messages([
            ("system", "당신은 프레시마켓 새벽배송 고객센터 AI입니다. 한국어 2문장 이내로 간결하게 답하세요."),
            ("human", "{q}"),
        ])
        | ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0)
        | StrOutputParser()
    )
    for token in chain.stream({"q": question}):
        if token:
            yield token


# ── 1) 세션 상태 초기화: 대화 목록과 Rerun 카운터 ──
if "messages" not in st.session_state:
    st.session_state["messages"] = []
    st.session_state["rerun_count"] = 0

st.session_state["rerun_count"] += 1

# ── 2) 사이드바: 스트리밍 모드 토글($0 vs 실시간) & Rerun 증발 방지 실험용 슬라이더 ──
with st.sidebar:
    st.title("⚡ 스트리밍 설정")
    mode = st.radio(
        "스트리밍 실행 모드",
        options=["📚 샘플 스트림 재생 ($0)", "⚡ 실시간 gpt-6-luna 스트리밍"],
        index=0,
        key="stream_mode",
    )
    delay_ms = st.slider("샘플 타자기 지연 (ms · Rerun 실험용)", 0, 80, 0, step=20, key="typing_delay_ms")
    st.divider()
    st.metric("스크립트 Rerun 횟수", f"{st.session_state['rerun_count']}회")
    st.metric("저장된 메시지 수", f"{len(st.session_state['messages'])}개")
    if st.button("🔄 대화 초기화", key="btn_reset"):
        st.session_state["messages"] = []
        st.rerun()

# ── 3) 메인 화면: 저장된 대화 재렌더링 (이 루프가 있어야 다음 Rerun에서 답변이 남습니다) ──
st.title("⚡ 부록 A-02 · `st.write_stream` & `session_state` 보존 챗봇")
st.caption("답변이 스트리밍된 뒤 왼쪽 사이드바 슬라이더를 움직여 Rerun이 일어나도 답변이 사라지지 않는지 확인하세요.")

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── 4) 새 질문 입력 → st.write_stream 실시간 출력 → 반환된 전체 문자열을 session_state에 저장 ──
prompt = st.chat_input("새벽배송 비밀번호·냉동 해동·보냉백 회수 기준을 물어보세요")
if mode.startswith("📚"):
    # 두 예시는 채팅창에서 직접 보낸 질문과 같은 경로로 처리합니다.
    left, right = st.columns(2)
    if left.button("공동현관 비밀번호", key="sample_access"):
        prompt = "새벽배송 비밀번호 입력 유의사항을 알려주세요"
    if right.button("해동 사진 접수 기한", key="sample_thaw"):
        prompt = "냉동 만두 해동 사진은 언제까지 접수해야 하나요?"
if prompt:
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if mode.startswith("⚡"):
            if not os.environ.get("OPENAI_API_KEY"):
                st.warning("OPENAI_API_KEY가 없어 샘플 스트림($0)으로 자동 전환해 재생합니다.")
                token_generator = sample_token_generator(prompt, delay_ms / 1000.0)
            else:
                token_generator = live_openai_generator(prompt)
        else:
            token_generator = sample_token_generator(prompt, delay_ms / 1000.0)

        full_answer = st.write_stream(token_generator)

    st.session_state["messages"].append({"role": "assistant", "content": full_answer})
