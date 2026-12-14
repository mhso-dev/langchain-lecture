"""MP-05 학생용 스타터 앱 — 사내 취업규칙 하이브리드 RAG 출처·보류 챗봇.

실행 (저장소 루트에서):
    uv run streamlit run apps-student/mini-projects/mp05_hr_hybrid_rag_starter.py

노트북(notebooks-student/unit-03/mp05_hr_policy_hybrid_rag_citation_chatbot.ipynb)에서
검증한 Kiwi BM25 + Vector RRF + Parent-Child + FlashRank 파이프라인을
아래 # TODO 1 ~ # TODO 6 빈칸에 옮겨 완성해 보세요!
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Callable, Optional

import streamlit as st
from flashrank import Ranker, RerankRequest
from kiwipiepy import Kiwi
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_lecture import load_course_env

load_course_env()

ABSTAIN_MESSAGE = (
    "제공된 사내 취업규칙 문서에서 해당 정보를 확인할 수 없어 답변을 보류합니다. "
    "피플팀(#people-help)에 문의해 주세요."
)

# TODO 1: 구판(2025)과 개정판(2027)을 구분해 `[출처: 파일명, 판본, 조항]`을 표기하고,
# 근거가 없으면 ABSTAIN_MESSAGE로 보류하도록 HR_SYSTEM_PROMPT를 완성하세요.
HR_SYSTEM_PROMPT = (
    "당신은 넥스트핀테크 HR 헬프데스크 챗봇입니다.\n"
    "[참고 근거]\n{{context}}"
)

HR_POLICY_SECTIONS: list[dict[str, str]] = [
    {
        "parent_id": "HR_2025_ART10",
        "source_file": "nextfintech_hr_policy_2025_v1.pdf",
        "version": "2025 구판 (v1.0)",
        "article": "제10조 (원격근무)",
        "category": "근무제도",
        "text": (
            "제10조(원격근무 운영 · 2025 구판) 정규직 임직원은 부서장 사전 승인을 받아 주 1회 재택근무를 신청할 수 있다. "
            "코어타임은 오전 10시부터 오후 5시까지이며, 수습 3개월 미만 직원은 전원 오피스 출근을 원칙으로 한다."
        ),
    },
    {
        "parent_id": "HR_2027_ART10",
        "source_file": "nextfintech_hr_policy_2027_v2.pdf",
        "version": "2027 개정판 (v2.0)",
        "article": "제10조 (하이브리드 원격근무)",
        "category": "근무제도",
        "text": (
            "제10조(하이브리드 원격근무제 · 2027 개정판) 전 임직원은 팀별 협업일을 제외하고 주 2회 원격근무를 자유롭게 선택할 수 있다. "
            "코어타임은 오전 11시부터 오후 4시까지로 단축한다. 단, 입사 3개월 미만 수습 사원과 보안등급 S1 금융망 직접 접근 프로젝트 "
            "투입 인원은 보안 통제 구역 내 오피스 출근을 의무로 하며 예외 적용 대상에서 제외한다."
        ),
    },
    {
        "parent_id": "HR_2027_ART14_2",
        "source_file": "nextfintech_hr_policy_2027_v2.pdf",
        "version": "2027 개정판 (v2.0)",
        "article": "제14조의2 (자기계발·AI 학습비)",
        "category": "복지",
        "text": (
            "제14조의2(자기계발 및 AI 역량 강화 지원 · 2027 개정판) 임직원 1인당 연간 지원 한도를 180만 원으로 상향하며, "
            "기술 도서·온라인 강좌·AI API 실습 크레딧·자격증 응시료를 포함한다. "
            "단, 결제 후 14일 이내 수료증 또는 영수증을 ERP에 미제출할 경우 해당 건은 차기 분기 정산으로 이월·보류된다."
        ),
    },
    {
        "parent_id": "HR_2027_HR305",
        "source_file": "nextfintech_hr_policy_2027_v2.pdf",
        "version": "2027 개정판 (v2.0)",
        "article": "HR-305 (경조사 휴가·축의금)",
        "category": "휴가",
        "text": (
            "코드 HR-305 경조사 유급휴가 및 지원금 개정 기준(2027 개정판): 본인 결혼 유급휴가 7일 및 축의금 150만 원, "
            "배우자 출산 휴가 20일(최대 3회 분할 사용 가능), 직계존속 조의 휴가 5일 및 조의금 100만 원을 지급한다."
        ),
    },
]

CONTENT_POS = {"NNG", "NNP", "VV", "VA", "XR", "SL", "SN"}
CODE_PATTERN = re.compile(r"제\d+조(?:의\d+)?|[A-Za-z]+-\d+|S\d+|202\d")


class KiwiBM25Retriever:
    """TODO 2: 노트북에서 작성한 Okapi BM25 검색기를 이 클래스에 옮겨 구현하세요."""

    def __init__(self, docs: list[Document], tokenizer: Callable[[str], list[str]], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.tokenizer = tokenizer
        self.k1, self.b = k1, b
        self.doc_freqs: list[Counter] = []
        self.doc_lens: list[int] = []
        self.avgdl: float = 1.0
        self.idf: dict[str, float] = {}

    def search(self, query: str, k: int = 8, version_filter: Optional[str] = None) -> list[Document]:
        # TODO 2: query를 토크나이즈하고 BM25 점수 상위 k개 Document를 반환하세요.
        return []


@st.cache_resource
def build_hr_search_engine():
    """TODO 3: Kiwi 사용자 사전 등록, Parent-Child 분할, InMemoryVectorStore, KiwiBM25Retriever, FlashRank를 초기화하세요."""
    kiwi = Kiwi()

    def tokenize_kiwi_hr(text: str) -> list[str]:
        morphs = [tok.form.lower() for tok in kiwi.tokenize(text) if tok.tag in CONTENT_POS]
        codes = [m.group(0).lower() for m in CODE_PATTERN.finditer(text)]
        return morphs + codes

    child_splitter = RecursiveCharacterTextSplitter(chunk_size=130, chunk_overlap=30)
    parent_store: dict[str, Document] = {}
    child_docs: list[Document] = []
    for row in HR_POLICY_SECTIONS:
        pid = row["parent_id"]
        header = f"[문서: {row['source_file']} | 판본: {row['version']} | 조항: {row['article']}]"
        meta = {
            "parent_id": pid,
            "source_file": row["source_file"],
            "version": row["version"],
            "article": row["article"],
        }
        parent_store[pid] = Document(page_content=f"{header}\n{row['text']}", metadata=meta)
        for c_idx, piece in enumerate(child_splitter.split_text(row["text"])):
            child_docs.append(Document(page_content=f"{header}\n{piece}", metadata={**meta, "chunk_id": f"{pid}_C{c_idx:02d}"}))

    vectorstore = InMemoryVectorStore.from_documents(child_docs, OpenAIEmbeddings(model="text-embedding-3-small"))
    bm25 = KiwiBM25Retriever(child_docs, tokenize_kiwi_hr)
    ranker = Ranker(model_name="ms-marco-MultiBERT-L-12", log_level="WARNING")
    return {
        "parent_store": parent_store,
        "child_count": len(child_docs),
        "vectorstore": vectorstore,
        "bm25": bm25,
        "ranker": ranker,
    }


def rrf_fuse_to_parents(
    parent_store: dict[str, Document],
    ranked_child_lists: list[list[Document]],
    top_k_parents: int = 6,
    rrf_k: int = 60,
) -> list[tuple[Document, float]]:
    """TODO 4: 자식 청크 검색 결과들을 parent_id 기준 RRF(1 / (rrf_k + rank))로 합산해 부모 문단을 복원하세요."""
    return []


def run_hr_rag_turn(
    engine: dict,
    question: str,
    version_choice: str = "전체 (2025 + 2027)",
    top_k: int = 3,
    min_rerank_score: float = 0.25,
) -> dict:
    """TODO 5: Hybrid RRF → FlashRank 재정렬 → 점수 미달 시 보류(Abstain) 게이트를 구현하고,
    TODO 6: ChatPromptTemplate | ChatOpenAI로 답변과 citations 리스트를 반환하세요.
    """
    return {
        "answer": "아직 # TODO 1~6이 구현되지 않았습니다. 구현 후 다시 질문해 주세요!",
        "abstained": False,
        "reason": "스타터 템플릿",
        "citations": [],
        "usage": None,
    }


def main() -> None:
    st.set_page_config(page_title="MP-05 스타터 · HR 하이브리드 RAG 챗봇", page_icon="📘", layout="wide")
    if "mp05_starter_messages" not in st.session_state:
        st.session_state["mp05_starter_messages"] = []

    with st.sidebar:
        st.title("⚙️ HR 검색 설정 (스타터)")
        version_choice = st.selectbox("취업규칙 판본 필터", ["전체 (2025 + 2027)", "2027 개정판 (v2.0)", "2025 구판 (v1.0)"])
        top_k = st.slider("top_k", 1, 5, 3)
        min_score = st.slider("보류 임계값", 0.05, 0.70, 0.25, 0.05)

    st.title("📘 [스타터] 넥스트핀테크 취업규칙 하이브리드 RAG 챗봇")
    engine = build_hr_search_engine()
    st.info(f"부모 조항 {len(engine['parent_store'])}개 / 자식 청크 {engine['child_count']}개 준비 완료")

    for msg in st.session_state["mp05_starter_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            for c in msg.get("citations", []):
                with st.expander(f"📄 {c['version']} · {c['article']} (Score={c['final_score']:.4f})"):
                    st.write(c["text"])

    if question := st.chat_input("취업규칙에 대해 질문해 보세요!"):
        result = run_hr_rag_turn(engine, question, version_choice=version_choice, top_k=top_k, min_rerank_score=min_score)
        st.session_state["mp05_starter_messages"].append({"role": "user", "content": question})
        st.session_state["mp05_starter_messages"].append(
            {"role": "assistant", "content": result["answer"], "citations": result["citations"]}
        )
        st.rerun()


if __name__ == "__main__":
    main()
