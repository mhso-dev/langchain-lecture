"""Unit 07-03 · 도구 호출이 눈에 보이고 대화를 기억하는 create_agent 챗봇 (DB 없음)

실행:  uv run streamlit run apps/unit-07/01_agent_tool_memory_chat.py

07-03 노트북의 도서관 도구 2개를 그대로 쓰고, 두 가지를 화면으로 확인합니다.
  1) 에이전트가 어떤 도구를 어떤 인자로 불렀는지 → st.expander로 실시간 표시
  2) 같은 thread_id면 앞 대화를 기억하는지(InMemorySaver) → "아까 그 책은 연장돼?"
"""

import json
import os
import uuid
from typing import Literal

import streamlit as st
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

from langchain_lecture import load_course_env

load_course_env()
os.environ["LANGSMITH_TRACING"] = "false"
st.set_page_config(page_title="동네 도서관 에이전트", page_icon="📚")

# ── 1) 07-03과 같은 인메모리 도서 장부와 도구 2개 ──
LIBRARY_CATALOG = {
    "LIB-101": {"title": "동네 빵집의 사계절", "collection_type": "general", "available": True, "wait_count": 0},
    "LIB-102": {"title": "주말 미술관 산책", "collection_type": "new_arrival", "available": False, "wait_count": 1},
    "LIB-103": {"title": "우리 동네 백년 사진첩", "collection_type": "reference_only", "available": True, "wait_count": 0},
}
LOAN_POLICIES = {
    "general": "일반 도서: 14일 대출, 예약자가 없으면 1회(7일) 연장 가능",
    "new_arrival": "신간: 7일 대출(연장 불가), 대출 중이면 최대 2명 예약 가능",
    "reference_only": "향토 보존자료: 관외 대출 불가, 2층 열람실 내 당일 열람만 가능",
}


@tool
def get_book_loan_status(book_id: str) -> str:
    """도서번호(예: LIB-101)로 제목, 자료 구분(collection_type), 비치 여부를 조회합니다."""
    book = LIBRARY_CATALOG.get(book_id.strip().upper())
    if book is None:
        return f"등록되지 않은 도서번호입니다: {book_id}"
    return json.dumps({"book_id": book_id.upper(), **book}, ensure_ascii=False)


@tool
def lookup_loan_policy(collection_type: Literal["general", "new_arrival", "reference_only"]) -> str:
    """자료 구분별 대출 기간과 연장·예약 규정을 조회합니다."""
    return LOAN_POLICIES[collection_type]


# ── 2) 에이전트와 대화 기록은 session_state에 한 번만 만듭니다 (rerun 돼도 유지) ──
if "agent" not in st.session_state:
    st.session_state.agent = create_agent(
        model=init_chat_model("openai:gpt-6-luna", reasoning_effort="none", temperature=0, use_responses_api=False),
        tools=[get_book_loan_status, lookup_loan_policy],
        system_prompt="동네 도서관 안내 에이전트입니다. 도서번호가 나오면 상태를 조회하고, 자료 구분으로 대출 규정을 확인해 짧게 답하세요.",
        checkpointer=InMemorySaver(),  # 같은 thread_id의 대화를 기억하는 메모리
    )
    st.session_state.thread_id = f"lib-{uuid.uuid4().hex[:8]}"
    st.session_state.history = []  # [(역할, 답변, 도구 기록 목록)]
config = {"configurable": {"thread_id": st.session_state.thread_id}}

with st.sidebar:
    st.caption(f"thread_id: `{st.session_state.thread_id}`")
    st.info("같은 thread_id 안에서는 앞 대화를 기억합니다. 'LIB-101 빌릴 수 있어?' 다음에 '아까 그 책 연장돼?'라고 물어보세요.")
    if st.button("🔄 새 대화 시작 (기억 초기화)"):
        st.session_state.clear()
        st.rerun()
    if st.button("세 권 대출 규정 비교", key="compare_loans"):
        st.caption("두 도구만 직접 실행합니다. 채팅 기록에는 남지 않습니다.")
        for book_id in LIBRARY_CATALOG:
            book = json.loads(get_book_loan_status.invoke({"book_id": book_id}))
            policy = lookup_loan_policy.invoke({"collection_type": book["collection_type"]})
            st.markdown(f"**{book_id} 지금 빌릴 수 있나요?**")
            st.write(f"비치={book['available']} · 대기={book['wait_count']}명")
            st.write(policy)


def show_tool_log(log: dict) -> None:
    """도구 호출 1건(요청 또는 결과)을 접었다 펼 수 있는 상자로 그립니다."""
    with st.expander(log["title"], expanded=False):
        st.code(log["body"], language="json")


# ── 3) 지난 대화 다시 그리기 ──
st.title("📚 동네 도서관 에이전트")
for role, text, logs in st.session_state.history:
    with st.chat_message(role):
        for log in logs:
            show_tool_log(log)
        st.write(text)

# ── 4) 새 질문: stream_mode="updates"로 model ↔ tools 단계를 하나씩 받아 바로 그립니다 ──
if prompt := st.chat_input("예: LIB-101 지금 빌릴 수 있나요?"):
    st.session_state.history.append(("user", prompt, []))
    st.chat_message("user").write(prompt)
    with st.chat_message("assistant"):
        logs, answer = [], ""
        stream = st.session_state.agent.stream(
            {"messages": [{"role": "user", "content": prompt}]}, config=config, stream_mode="updates"
        )
        for update in stream:
            for node, data in update.items():
                for msg in (data or {}).get("messages", []):
                    if node == "model" and msg.tool_calls:  # 모델이 도구 호출을 제안한 단계
                        for call in msg.tool_calls:
                            logs.append({"title": f"🔧 도구 호출: {call['name']}", "body": json.dumps(call["args"], ensure_ascii=False)})
                            show_tool_log(logs[-1])
                    elif node == "tools":  # 도구가 실제로 실행된 단계
                        logs.append({"title": f"📦 도구 결과: {msg.name}", "body": str(msg.content)})
                        show_tool_log(logs[-1])
                    elif node == "model":  # 도구 호출 없는 마지막 답변
                        answer = msg.content
        st.write(answer)
    st.session_state.history.append(("assistant", answer, logs))
