"""Unit 03 · 중간 실습 — 청킹 & 검색기 놀이터 (프레시마켓 P100/B200 이용가이드).

실행 (저장소 루트에서): uv run streamlit run apps/unit-03/00_rag_retriever_playground.py
"""

import streamlit as st
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings

from langchain_lecture import load_course_env
from langchain_lecture.rag_baseline import load_manual_pages, split_manual_pages

load_course_env()  # .env 파일의 OPENAI_API_KEY를 불러옵니다.
st.set_page_config(page_title="Unit 03 · 검색기 놀이터", page_icon="🔎", layout="wide")


@st.cache_data
def load_pages():
    """① PDF 3종(P100 v1.0 · P100 v2.0 · B200 v2.0)을 한 번만 읽어 둡니다."""
    return load_manual_pages()


@st.cache_resource
def build_store(chunk_size: int, chunk_overlap: int):
    """② 청킹 설정이 바뀔 때만 다시 쪼개고 임베딩합니다 (같은 설정이면 캐시 재사용)."""
    chunks = split_manual_pages(load_pages(), chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    store = InMemoryVectorStore.from_documents(chunks, OpenAIEmbeddings(model="text-embedding-3-small"))
    return store, len(chunks)


def highlight(text: str, query: str) -> str:
    """질문에 들어 있는 단어(2글자 이상)를 본문에서 주황색 배경으로 칠합니다."""
    for word in set(query.split()):
        if len(word) >= 2 and word in text:
            text = text.replace(word, f":orange-background[{word}]")
    return text


# ─── 사이드바: 조작 패널 ──────────────────────────────────────────────
with st.sidebar:
    st.title("🎛️ 실험 설정")
    chunk_size = st.slider("chunk_size (청크 최대 글자 수)", 200, 800, 420, 20)
    chunk_overlap = st.slider("chunk_overlap (겹침 글자 수)", 0, 150, 90, 10)
    top_k = st.slider("top_k (가져올 문단 수)", 1, 6, 3)
    version = st.radio("판본 필터", ["전체", "v1.0", "v2.0"], horizontal=True)
    st.caption("08강은 질문만 바꿔 첫 문단을 비교하세요. 새 분할 설정은 문서를 다시 임베딩합니다. 질문이 있으면 화면을 다시 그릴 때마다 질문 임베딩 비용도 듭니다.")

# ─── 메인: 색인 정보 → 질문 → 검색 결과 카드 ─────────────────────────────
st.title("🔎 청킹 & 검색기 놀이터")
store, n_chunks = build_store(chunk_size, chunk_overlap)

col1, col2, col3 = st.columns(3)
col1.metric("전체 청크 수", f"{n_chunks}개")
col2.metric("chunk_size / overlap", f"{chunk_size} / {chunk_overlap}")
col3.metric("판본 필터", version)

question = st.text_input(
    "질문을 입력하세요",
    value="단순 변심 반품 기한은 며칠인가요?",
    help="아래 실험 목록에서 질문을 하나씩 복사해 검색하세요. 검색된 카드에 답이 있는지 본문까지 읽어 보세요.",
)

if question.strip():
    # 판본 필터: '전체'가 아니면 metadata["version"]이 같은 문서만 남기는 함수를 넘깁니다.
    doc_filter = None
    if version != "전체":
        doc_filter = lambda doc: doc.metadata["version"] == version  # noqa: E731

    results = store.similarity_search_with_score(question, k=top_k, filter=doc_filter)
    st.subheader(f"검색 결과 Top-{len(results)}")

    for rank, (doc, score) in enumerate(results, 1):
        m = doc.metadata
        title = f"#{rank} · {m['product_model']} {m['version']} · {m['page_num']}쪽 · 유사도 {score:.3f}"
        with st.expander(title, expanded=(rank == 1)):
            st.markdown(highlight(doc.page_content, question))
            st.caption(f"chunk_id = {m['chunk_id']} | {len(doc.page_content)}자")

    if not results:
        st.warning("조건에 맞는 문단이 없습니다. 판본 필터를 '전체'로 바꿔 보세요.")

with st.expander("🧪 해 볼 만한 실험 4가지"):
    st.markdown(
        """
        **08강 · 같은 주제의 표현과 다른 주제 비교**

        - 새벽배송 받은 은색 보냉가방을 문 앞에 내놓으면 기사님이 다시 가져가시나요?
        - 다회용 알루미늄 보냉백 자동 회수 조건
        - 오늘 점심에 먹을 김치찌개 맛집 추천

        **11강 · v2.0 판본에서 비교할 질문**

        - 프레시패스 P100 개정약관 v2.0의 단순 변심 반품 기한은 며칠인가요?
        - 프레시패스 P100 개정약관 v2.0의 무료 새벽배송 최소 주문 금액은 얼마인가요?
        - 스마트 냉장고 앱의 월 구독료는 얼마인가요?

        1. `chunk_size`를 200 → 800으로 올리며 **전체 청크 수**가 어떻게 줄어드는지 보세요.
        2. 질문 `"8시간 상온 방치 해동 시 무상 반품?"` + `chunk_overlap` 0 vs 120 — 2쪽 원칙과 3쪽 예외가 한 카드에 담기나요?
        3. 판본 필터 `v1.0` vs `v2.0`으로 **반품 기한 7일 vs 14일** 카드가 바뀌는지 확인하세요.
        4. `top_k`를 1로 줄이면 정답 문단이 잘려 나가는 질문을 찾아보세요.
        """
    )
