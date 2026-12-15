"""Unit 03 · 16강 — 출처가 보이는 Streamlit RAG 챗봇 (프레시마켓 이용가이드).

실행 (저장소 루트에서): uv run streamlit run apps/unit-03/01_rag_chatbot.py

앱 구조 3단 지도
  ① 캐시 2종   : load_and_split_pdfs(@st.cache_data) → build_vectorstore(@st.cache_resource)
  ② 1턴 RAG    : run_rag_turn() = 검색 → 출처 문맥 조립 → LLM 답변
  ③ 화면       : main() = 사이드바 설정 · 대화 기록 · 입력창
"""

import streamlit as st
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from langchain_lecture import load_course_env
from langchain_lecture.rag_baseline import MANUAL_METADATA, format_docs_with_citations, load_manual_pages, split_manual_pages

load_course_env()  # .env 파일의 OPENAI_API_KEY를 불러옵니다.

PDF_CATALOG = MANUAL_METADATA  # 파일명 → {등급, 판본, ...} (P100 v1.0 · P100 v2.0 · B200 v2.0)
ABSTAIN = "제공된 문서에서 해당 정보를 확인할 수 없어 답변을 보류합니다."
SYSTEM_PROMPT = (
    "당신은 프레시마켓 고객행복센터 RAG 어시스턴트입니다. 아래 [참고 근거]에 적힌 사실만 사용해 한국어로 답하세요.\n"
    "답변 끝에 `[출처: 파일명, 판본, N쪽]` 형식으로 인용하세요. 예: `[출처: freshmarket_p100_guide_v2.pdf, v2.0, 1쪽]`\n"
    f"근거에 답이 없으면 추측하지 말고 정확히 \"{ABSTAIN}\"라고만 답하세요.\n\n[참고 근거]\n{{context}}"
)


# ─── ① 캐시 2종 ──────────────────────────────────────────────────────
@st.cache_data
def load_and_split_pdfs(selected_files: tuple, chunk_size: int, chunk_overlap: int) -> list[dict]:
    """데이터 캐시: PDF 읽기 + 청킹 결과를 저장합니다. 인자(=캐시 키)가 바뀌면 새로 계산해요."""
    pages = load_manual_pages(list(selected_files))
    chunks = split_manual_pages(pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return [{"text": c.page_content, "metadata": c.metadata} for c in chunks]


@st.cache_resource
def build_vectorstore(selected_files: tuple, chunk_size: int, chunk_overlap: int):
    """리소스 캐시: 임베딩 + 벡터 저장소 객체를 한 번만 만들어 모든 사용자가 함께 씁니다."""
    rows = load_and_split_pdfs(selected_files, chunk_size, chunk_overlap)
    docs = [Document(page_content=r["text"], metadata=r["metadata"]) for r in rows]
    store = InMemoryVectorStore.from_documents(docs, OpenAIEmbeddings(model="text-embedding-3-small"))
    return store, len(docs)


# ─── ② 1턴 RAG ──────────────────────────────────────────────────────
def run_rag_turn(vectorstore, question: str, top_k: int = 3) -> dict:
    """검색 → 출처 문맥 조립 → LLM 답변을 한 번에 실행하고, 화면용 근거 카드 정보도 함께 돌려줍니다."""
    scored = vectorstore.similarity_search_with_score(question, k=top_k)
    docs = [doc for doc, _ in scored]
    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", "{question}")])
    llm = ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0.0)
    message = (prompt | llm).invoke({"context": format_docs_with_citations(docs), "question": question})

    candidates = [
        {"source_file": d.metadata["source_file"], "version": d.metadata["version"],
         "page_num": d.metadata["page_num"], "score": round(score, 4), "text": d.page_content}
        for d, score in scored
    ]
    return {"answer": message.content, "candidates": candidates, "usage": message.usage_metadata}


# ─── ③ 화면 ─────────────────────────────────────────────────────────
def main():
    st.set_page_config(page_title="Unit 03 · RAG 챗봇", page_icon="🥬", layout="wide")
    if "messages" not in st.session_state:  # 사용자별 대화 기록 (브라우저 탭마다 따로)
        st.session_state["messages"] = []
        st.session_state["last_usage"] = None

    with st.sidebar:
        st.title("⚙️ 검색 설정")
        files = st.multiselect("검색할 문서", list(PDF_CATALOG), default=list(PDF_CATALOG))
        chunk_size = st.slider("chunk_size", 200, 800, 420, 20)
        chunk_overlap = st.slider("chunk_overlap", 0, 150, 90, 10)
        top_k = st.slider("top_k", 1, 6, 3)
        st.divider()
        usage = st.session_state["last_usage"]
        st.metric("직전 턴 총 토큰", usage["total_tokens"] if usage else 0)
        if st.button("🗑️ 대화 기록 초기화", width="stretch"):
            st.session_state["messages"] = []
            st.session_state["last_usage"] = None
            st.rerun()

    st.title("🥬 프레시마켓 이용가이드 RAG 챗봇")
    if not files:
        st.warning("사이드바에서 문서를 하나 이상 골라 주세요.")
        st.stop()
    vectorstore, n_chunks = build_vectorstore(tuple(sorted(files)), chunk_size, chunk_overlap)
    st.info(f"색인 완료: {n_chunks}개 청크 (chunk_size={chunk_size}, overlap={chunk_overlap})")

    for msg in st.session_state["messages"]:  # 지금까지의 대화 다시 그리기
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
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
            {"role": "assistant", "content": result["answer"], "candidates": result["candidates"]}
        )
        st.session_state["last_usage"] = result["usage"]
        st.rerun()  # 사이드바 토큰 숫자까지 최신 값으로 다시 그리기


if __name__ == "__main__":
    main()
