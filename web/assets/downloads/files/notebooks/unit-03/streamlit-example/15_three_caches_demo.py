"""Unit 03 · 15강 — 앱 공용 캐시 2종(@st.cache_data · @st.cache_resource)과 사용자별 st.session_state 격리 비교 ($0).

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-03/streamlit-example/15_three_caches_demo.py
"""

import streamlit as st

from langchain_lecture.rag_baseline import MANUAL_METADATA, load_manual_pages, split_manual_pages


def build_cache_key(pdf_names: tuple[str, ...], chunk_size: int, chunk_overlap: int) -> str:
    """선택 순서에 흔들리지 않도록 정렬된 파일명 튜플과 청킹 설정으로 정규화 캐시 키를 만듭니다."""
    return f"{'+'.join(sorted(pdf_names))}::sz={chunk_size}::ov={chunk_overlap}"


@st.cache_resource
def get_shared_resource() -> dict:
    """②-b 리소스 캐시: 서버 전체에서 단 1번만 생성되어 모든 브라우저 탭이 같은 객체(id)를 공유합니다."""
    return {"name": "FreshMarket Shared Index Registry", "data_compute_count": 0}


@st.cache_data
def load_cached_chunks(pdf_names: tuple[str, ...], chunk_size: int, chunk_overlap: int) -> dict:
    """②-a 데이터 캐시: 같은 인자면 재계산 없이 복사본을 돌려주고, 인자가 바뀌면 새로 청킹합니다 ($0)."""
    get_shared_resource()["data_compute_count"] += 1
    pages = load_manual_pages(list(pdf_names))
    chunks = split_manual_pages(pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return {
        "cache_key": build_cache_key(pdf_names, chunk_size, chunk_overlap),
        "chunk_count": len(chunks),
        "first_chunk_id": chunks[0].metadata["chunk_id"] if chunks else "",
    }


def main():
    st.set_page_config(page_title="15강 · 공용 캐시 vs 세션 상태 격리", page_icon="🗄️", layout="wide")
    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    with st.sidebar:
        st.title("⚙️ 공용 캐시 인자")
        files = st.multiselect(
            "대상 PDF",
            list(MANUAL_METADATA),
            default=["freshmarket_p100_guide_v2.pdf"],
            key="files",
        )
        chunk_size = st.slider("chunk_size", 200, 600, 420, 20, key="chunk_size")
        chunk_overlap = st.slider("chunk_overlap", 0, 120, 90, 10, key="chunk_overlap")
        if st.button("🗑️ 내 탭 메모 초기화", key="clear_memo", width="stretch"):
            st.session_state["messages"] = []
            st.rerun()

    st.title("🗄️ 앱 공용 캐시 2종 vs 사용자별 세션 상태 격리 실험 ($0)")
    st.caption("브라우저 탭 2개를 열어 공용 리소스 id는 같고 대화 메모장은 탭마다 분리되는지 확인하세요.")
    if not files:
        st.warning("사이드바에서 PDF를 하나 이상 선택해 주세요.")
        st.stop()

    shared_res = get_shared_resource()
    chunk_data = load_cached_chunks(tuple(sorted(files)), chunk_size, chunk_overlap)

    st.session_state["shared_resource_id"] = id(shared_res)
    st.session_state["chunk_data_copy_id"] = id(chunk_data)
    st.session_state["cache_key"] = chunk_data["cache_key"]
    st.session_state["chunk_count"] = chunk_data["chunk_count"]
    st.session_state["data_compute_count"] = shared_res["data_compute_count"]

    col1, col2, col3 = st.columns(3)
    col1.metric("@st.cache_data 누적 계산 횟수", f"{shared_res['data_compute_count']}회")
    col2.metric("분할 청크 수", f"{chunk_data['chunk_count']}개")
    col3.metric("@st.cache_resource 객체 id", str(id(shared_res)))
    st.info(f"정규화 캐시 키: `{chunk_data['cache_key']}` | 복사본 dict id: `{id(chunk_data)}`")

    st.subheader("③ 현재 브라우저 탭 전용 대화 메모장 (`st.session_state['messages']`)")
    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if memo := st.chat_input("현재 탭 전용 상담 메모를 입력해 보세요 (다른 탭에는 보이지 않음)"):
        st.session_state["messages"].append({"role": "user", "content": memo})
        st.rerun()


if __name__ == "__main__":
    main()
