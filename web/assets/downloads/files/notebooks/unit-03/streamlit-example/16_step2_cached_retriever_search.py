"""Unit 03 · 16강 Step 2 — @st.cache_resource 벡터 저장소 연결 및 근거 카드 검색 검증기.

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-03/streamlit-example/16_step2_cached_retriever_search.py
"""

import streamlit as st
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings

from langchain_lecture import load_course_env
from langchain_lecture.rag_baseline import MANUAL_METADATA, load_manual_pages, split_manual_pages

load_course_env()
PDF_CATALOG = MANUAL_METADATA


@st.cache_data
def load_and_split_pdfs(selected_files: tuple[str, ...], chunk_size: int, chunk_overlap: int) -> list[dict]:
    """1단계 데이터 캐시: PDF 페이지 로딩과 청킹 결과를 직렬화 가능한 dict 리스트로 캐싱합니다."""
    pages = load_manual_pages(list(selected_files))
    chunks = split_manual_pages(pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return [{"text": c.page_content, "metadata": c.metadata} for c in chunks]


@st.cache_resource
def build_vectorstore(selected_files: tuple[str, ...], chunk_size: int, chunk_overlap: int):
    """2단계 리소스 캐시: 임베딩과 인메모리 벡터 저장소 객체를 설정별로 1번만 생성해 공유합니다."""
    rows = load_and_split_pdfs(selected_files, chunk_size, chunk_overlap)
    docs = [Document(page_content=r["text"], metadata=r["metadata"]) for r in rows]
    store = InMemoryVectorStore.from_documents(docs, OpenAIEmbeddings(model="text-embedding-3-small"))
    return store, len(docs)


def search_candidates(vectorstore, query: str, top_k: int) -> list[dict]:
    """질문과 가장 가까운 상위 top_k 문단을 찾아 근거 카드용 dict 리스트로 반환합니다."""
    scored = vectorstore.similarity_search_with_score(query, k=top_k)
    return [
        {
            "source_file": doc.metadata["source_file"],
            "version": doc.metadata["version"],
            "page_num": doc.metadata["page_num"],
            "score": round(score, 4),
            "text": doc.page_content,
        }
        for doc, score in scored
    ]


def main():
    st.set_page_config(page_title="16강 Step 2 · 캐시 검색 검증기", page_icon="🔎", layout="wide")

    with st.sidebar:
        st.title("⚙️ Step 2 · 색인 설정")
        files = st.multiselect("검색할 문서", list(PDF_CATALOG), default=list(PDF_CATALOG), key="files")
        chunk_size = st.slider("chunk_size", 200, 800, 420, 20, key="chunk_size")
        chunk_overlap = st.slider("chunk_overlap", 0, 150, 90, 10, key="chunk_overlap")
        top_k = st.slider("top_k", 1, 6, 3, key="top_k")

    st.title("🔎 Step 2. 벡터 검색 & 근거 문서 카드 검증기")
    st.caption("LLM을 붙이기 전에 검색기가 올바른 판본(v1.0 vs v2.0)과 쪽수를 가져오는지 먼저 확인합니다.")
    if not files:
        st.warning("사이드바에서 문서를 하나 이상 골라 주세요.")
        st.stop()

    vectorstore, n_chunks = build_vectorstore(tuple(sorted(files)), chunk_size, chunk_overlap)
    st.info(f"색인 완료: {n_chunks}개 청크 (chunk_size={chunk_size}, overlap={chunk_overlap})")

    query = st.text_input(
        "검색어를 입력하세요",
        value="",
        placeholder="예: 프레시패스 P100의 단순 변심 반품 신청 기한은 며칠인가요?",
        key="query",
        help="판본을 뺀 반품 질문과 ‘프레시마켓 전용 스마트 냉장고 자동 재주문 앱의 iOS 최소 지원 버전과 월 구독료는 얼마인가요?’를 비교하세요. 카드에 답이 있나요?",
    )
    if query.strip():
        candidates = search_candidates(vectorstore, query, top_k=top_k)
        st.session_state["last_candidates"] = candidates
        st.subheader(f"상위 {len(candidates)}개 근거 문서 카드")
        for rank, c in enumerate(candidates, 1):
            header = f"#{rank} · 📄 {c['source_file']} · {c['version']} · {c['page_num']}쪽 · 유사도 {c['score']}"
            with st.expander(header, expanded=(rank == 1)):
                st.write(c["text"])


if __name__ == "__main__":
    main()
