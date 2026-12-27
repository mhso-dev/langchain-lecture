"""Unit 03 · 16강 Step 1 — @st.cache_data 기반 PDF 선택 · 청킹 미리보기 ($0).

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-03/streamlit-example/16_step1_cached_pdf_chunker.py
"""

import streamlit as st

from langchain_lecture import load_course_env
from langchain_lecture.rag_baseline import MANUAL_METADATA, load_manual_pages, split_manual_pages

load_course_env()
PDF_CATALOG = MANUAL_METADATA


@st.cache_data
def load_and_split_pdfs(selected_files: tuple[str, ...], chunk_size: int, chunk_overlap: int) -> list[dict]:
    """데이터 캐시($0): 선택된 PDF와 청킹 크기가 바뀔 때만 새로 읽고 쪼갭니다."""
    pages = load_manual_pages(list(selected_files))
    chunks = split_manual_pages(pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return [
        {
            "chunk_id": c.metadata["chunk_id"],
            "source_file": c.metadata["source_file"],
            "version": c.metadata["version"],
            "page_num": c.metadata["page_num"],
            "chars": len(c.page_content),
            "preview": c.page_content.replace("\n", " ")[:90],
        }
        for c in chunks
    ]


def main():
    st.set_page_config(page_title="16강 Step 1 · PDF 청킹 캐시", page_icon="📄", layout="wide")

    with st.sidebar:
        st.title("⚙️ Step 1 · 청킹 설정")
        files = st.multiselect(
            "검색할 문서",
            list(PDF_CATALOG),
            default=["freshmarket_p100_guide_v2.pdf"],
            key="files",
        )
        chunk_size = st.slider("chunk_size", 200, 800, 420, 20, key="chunk_size")
        chunk_overlap = st.slider("chunk_overlap", 0, 150, 90, 10, key="chunk_overlap")

    st.title("📄 Step 1. PDF 로딩 & 청킹 캐시 확인기 ($0)")
    st.caption("API 호출 없이 @st.cache_data로 분할된 청크 개수와 메타데이터 표를 먼저 점검합니다.")
    if not files:
        st.warning("사이드바에서 문서를 하나 이상 골라 주세요.")
        st.stop()

    selected_tuple = tuple(sorted(files))
    rows = load_and_split_pdfs(selected_tuple, chunk_size, chunk_overlap)
    st.session_state["chunk_count"] = len(rows)

    st.info(f"청킹 완료: {len(rows)}개 청크 (문서 {len(selected_tuple)}종, chunk_size={chunk_size}, overlap={chunk_overlap})")
    st.dataframe(rows, width="stretch")


if __name__ == "__main__":
    main()
