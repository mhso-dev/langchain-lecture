"""Unit 03 · 16강 Step 3 — 출처 근거 expander와 표준 보류 배너를 갖춘 완성형 Streamlit RAG 챗봇.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-03/streamlit-example/16_step3_cited_rag_chatbot.py
"""

import os

import streamlit as st
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from langchain_lecture import load_course_env
from langchain_lecture.rag_baseline import (
    MANUAL_METADATA,
    format_docs_with_citations,
    load_manual_pages,
    split_manual_pages,
)

load_course_env()
os.environ.setdefault("LANGSMITH_TRACING", "false")

PDF_CATALOG = MANUAL_METADATA
ABSTAIN = "제공된 문서에서 해당 정보를 확인할 수 없어 답변을 보류합니다."
SYSTEM_PROMPT = (
    "당신은 프레시마켓 고객행복센터 RAG 어시스턴트입니다. 아래 [참고 근거]에 적힌 사실만 사용해 한국어로 답하세요.\n"
    "답변 끝에 `[출처: 파일명, 판본, N쪽]` 형식으로 인용하세요. 예: `[출처: freshmarket_p100_guide_v2.pdf, v2.0, 1쪽]`\n"
    f"근거에 답이 없으면 추측하지 말고 정확히 \"{ABSTAIN}\"라고만 답하세요.\n\n[참고 근거]\n{{context}}"
)


@st.cache_data
def load_and_split_pdfs(selected_files: tuple[str, ...], chunk_size: int, chunk_overlap: int) -> list[dict]:
    """①-a 데이터 캐시: PDF 읽기 + 청킹 결과를 인자 조합별로 저장합니다."""
    pages = load_manual_pages(list(selected_files))
    chunks = split_manual_pages(pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return [{"text": c.page_content, "metadata": c.metadata} for c in chunks]


@st.cache_resource
def build_vectorstore(selected_files: tuple[str, ...], chunk_size: int, chunk_overlap: int):
    """①-b 리소스 캐시: 임베딩 + 벡터 저장소 객체를 한 번만 만들어 공유합니다."""
    rows = load_and_split_pdfs(selected_files, chunk_size, chunk_overlap)
    docs = [Document(page_content=r["text"], metadata=r["metadata"]) for r in rows]
    store = InMemoryVectorStore.from_documents(docs, OpenAIEmbeddings(model="text-embedding-3-small"))
    return store, len(docs)


def is_standard_abstain(answer: str) -> bool:
    """보류 문장 뒤에 임의 추측 문장이 덧붙지 않고 표준 보류 문장과 정확히 일치하는지 검사합니다."""
    return answer.split() == ABSTAIN.split()


def run_rag_turn(vectorstore, question: str, top_k: int = 3) -> dict:
    """② 1턴 RAG: 검색 → 출처 문맥 조립 → LLM 답변과 근거 카드 정보를 함께 반환합니다."""
    scored = vectorstore.similarity_search_with_score(question, k=top_k)
    docs = [doc for doc, _ in scored]
    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", "{question}")])
    llm = ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0.0)
    message = (prompt | llm).invoke({"context": format_docs_with_citations(docs), "question": question})
    candidates = [
        {
            "source_file": d.metadata["source_file"],
            "version": d.metadata["version"],
            "page_num": d.metadata["page_num"],
            "score": round(score, 4),
            "text": d.page_content,
        }
        for d, score in scored
    ]
    answer = message.content
    return {
        "answer": answer,
        "abstained": is_standard_abstain(answer),
        "candidates": candidates,
        "usage": message.usage_metadata,
    }


def main():
    st.set_page_config(page_title="16강 Step 3 · 출처 RAG 챗봇", page_icon="🥬", layout="wide")
    if "messages" not in st.session_state:
        st.session_state["messages"] = []
        st.session_state["last_usage"] = None

    with st.sidebar:
        st.title("⚙️ 검색 설정")
        files = st.multiselect("검색할 문서", list(PDF_CATALOG), default=list(PDF_CATALOG), key="files")
        chunk_size = st.slider("chunk_size", 200, 800, 420, 20, key="chunk_size")
        chunk_overlap = st.slider("chunk_overlap", 0, 150, 90, 10, key="chunk_overlap")
        top_k = st.slider("top_k", 1, 6, 3, key="top_k")
        st.divider()
        usage = st.session_state["last_usage"]
        st.metric("직전 턴 총 토큰", usage["total_tokens"] if usage else 0)
        if st.button("🗑️ 대화 초기화", key="reset_chat", width="stretch"):
            st.session_state["messages"] = []
            st.session_state["last_usage"] = None
            st.rerun()

    st.title("🥬 Step 3. 프레시마켓 이용가이드 출처 RAG 챗봇")
    if not files:
        st.warning("사이드바에서 문서를 하나 이상 골라 주세요.")
        st.stop()

    vectorstore, n_chunks = build_vectorstore(tuple(sorted(files)), chunk_size, chunk_overlap)
    st.info(f"색인 완료: {n_chunks}개 청크 (chunk_size={chunk_size}, overlap={chunk_overlap})")

    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("abstained"):
                st.warning("제공된 문서에서 해당 정보를 확인할 수 없습니다. (문서 밖 질문 표준 보류)")
            for c in msg.get("candidates", []):
                with st.expander(f"📄 {c['source_file']} · {c['version']} · {c['page_num']}쪽 · 유사도 {c['score']}"):
                    st.write(c["text"])

    sample = st.selectbox("비교할 질문", [
        "프레시패스 P100 개정약관 v2.0의 단순 변심 반품 신청 기한은 며칠인가요?",
        "프레시마켓 전용 스마트 냉장고 자동 재주문 앱의 iOS 최소 지원 버전과 월 구독료는 얼마인가요?",
        "프레시패스 P100의 단순 변심 반품 신청 기한은 며칠인가요?",
        "일반택배 베이직 B200의 무료 배송 최소 주문 금액은 얼마인가요?",
    ])
    question = st.chat_input("직접 질문을 입력하세요")
    if st.button("선택한 질문 보내기", key="send_sample"):
        question = sample

    if question:
        result = run_rag_turn(vectorstore, question, top_k)
        st.session_state["messages"].append({"role": "user", "content": question})
        st.session_state["messages"].append(
            {
                "role": "assistant",
                "content": result["answer"],
                "abstained": result["abstained"],
                "candidates": result["candidates"],
            }
        )
        st.session_state["last_usage"] = result["usage"]
        st.rerun()


if __name__ == "__main__":
    main()
