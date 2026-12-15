"""MP-05 학생용 스타터 앱 — 사내 취업규칙 하이브리드 RAG 출처·보류 챗봇.

실행 (저장소 루트에서):
    uv run streamlit run apps-student/mini-projects/mp05_hr_hybrid_rag_starter.py

노트북(notebooks-student/unit-03/mp05_hr_policy_hybrid_rag_citation_chatbot.ipynb)에서
검증한 Kiwi BM25 + Vector RRF + Parent-Child + FlashRank 파이프라인을
아래 # TODO 1 ~ # TODO 7 빈칸에 옮겨 완성해 보세요!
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

# TODO 1: 구판(2025)과 개정판(2027) 출처 표기 및 근거 부족 보류(ABSTAIN_MESSAGE) 규칙을 담은 HR_SYSTEM_PROMPT를 완성하세요.
#   ① 채울 내용: `[출처: 파일명, 판본, 조항]` 표기 지침과 근거 부재 시 ABSTAIN_MESSAGE 출력 규칙 추가
#   ② 입출력/계약: `{context}` 플레이스홀더를 포함한 시스템 프롬프트 문자열(`str`)
#   ③ 확인 기준: "{context}" 포함 및 구판/개정판·출처·보류 지침 명시
HR_SYSTEM_PROMPT = (
    "당신은 넥스트핀테크 HR 헬프데스크 챗봇입니다.\n"
    "[참고 근거]\n{context}"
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
        "parent_id": "HR_2025_ART14_2",
        "source_file": "nextfintech_hr_policy_2025_v1.pdf",
        "version": "2025 구판 (v1.0)",
        "article": "제14조의2 (자기계발·도서비)",
        "category": "복지",
        "text": (
            "제14조의2(자기계발 및 도서 구입비 지원 · 2025 구판) 임직원 1인당 연간 120만 원 한도 내에서 "
            "직무 관련 강의 수강료와 전문 도서 구입비를 실비 정산한다. 영수증은 결제일로부터 30일 이내 제출한다."
        ),
    },
    {
        "parent_id": "HR_2025_HR305",
        "source_file": "nextfintech_hr_policy_2025_v1.pdf",
        "version": "2025 구판 (v1.0)",
        "article": "HR-305 (경조사 휴가·축의금)",
        "category": "휴가",
        "text": (
            "코드 HR-305 경조사 유급휴가 및 지원금 기준(2025 구판): 본인 결혼 유급휴가 5일 및 축의금 100만 원, "
            "배우자 출산 휴가 10일, 직계존속 조의 휴가 5일을 부여한다. 휴가는 사유 발생일 포함 30일 이내 사용한다."
        ),
    },
    {
        "parent_id": "HR_2025_HR410",
        "source_file": "nextfintech_hr_policy_2025_v1.pdf",
        "version": "2025 구판 (v1.0)",
        "article": "HR-410 (야간 교통비)",
        "category": "경비",
        "text": (
            "코드 HR-410 야간 업무 택시비 지원(2025 구판): 평일 23시 이후 퇴근 시 법인카드로 최대 3만 원까지 지원한다. "
            "심야 할증 영수증과 사내 메신저 야근 승인 기록을 함께 첨부해야 한다."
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
            "배우자 출산 휴가 20일(최대 3회 분할 사용 가능), 직계존속 조의 휴가 5일 및 조의금 100만 원을 지급한다. "
            "결혼 휴가는 예식일 기준 90일 이내 분할 사용을 허용한다."
        ),
    },
    {
        "parent_id": "HR_2027_HR410",
        "source_file": "nextfintech_hr_policy_2027_v2.pdf",
        "version": "2027 개정판 (v2.0)",
        "article": "HR-410 (야간 택시비·식대)",
        "category": "경비",
        "text": (
            "코드 HR-410 야간 업무 택시비 및 석식 지원(2027 개정판): 평일 22시 이후 퇴근하거나 주말 긴급 장애 대응 시 "
            "법인카드 실비로 심야 할증 포함 최대 5만 원까지 택시비를 지원한다. 평일 야근 석식대는 1인당 18,000원 한도이며 "
            "주류 결제 금액은 정산에서 전액 제외된다."
        ),
    },
    {
        "parent_id": "HR_2027_W202",
        "source_file": "nextfintech_hr_policy_2027_v2.pdf",
        "version": "2027 개정판 (v2.0)",
        "article": "W-202 (육아기 근로시간 단축)",
        "category": "휴가",
        "text": (
            "코드 W-202 육아기 근로시간 단축 및 유연근무(2027 개정판): 만 12세 이하 자녀를 양육하는 임직원은 "
            "주당 15시간~30시간 범위에서 최대 3년간 근로시간 단축을 신청할 수 있다. "
            "단축 개시 14일 전 피플팀 포털에 가족관계증명서와 함께 신청서를 제출하면 승인된다."
        ),
    },
    {
        "parent_id": "HR_2027_MEAL",
        "source_file": "nextfintech_hr_policy_2027_v2.pdf",
        "version": "2027 개정판 (v2.0)",
        "article": "제21조 (중식대 및 사내 카페)",
        "category": "복지",
        "text": (
            "제21조(중식대 및 사내 라운지 복지 · 2027 개정판) 평일 오피스 출근 및 원격근무일 모두 식권 앱을 통해 "
            "1일 15,000원의 중식 포인트를 자동 지급한다. 미사용 포인트는 당월 말일 자정에 소멸되며 현금 환급은 불가하다."
        ),
    },
]

CONTENT_POS = {"NNG", "NNP", "VV", "VA", "XR", "SL", "SN"}
CODE_PATTERN = re.compile(r"제\d+조(?:의\d+)?|[A-Za-z]+-\d+|S\d+|202\d")


class KiwiBM25Retriever:
    """노트북에서 작성한 Okapi BM25 검색기를 이 클래스에 옮겨 구현하세요."""

    def __init__(self, docs: list[Document], tokenizer: Callable[[str], list[str]], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.tokenizer = tokenizer
        self.k1, self.b = k1, b
        self.doc_freqs: list[Counter] = []
        self.doc_lens: list[int] = []
        self.avgdl: float = 1.0
        self.idf: dict[str, float] = {}
        # TODO 2: 각 문서를 tokenizer로 분해해 doc_freqs, doc_lens, avgdl, idf(math.log 기반)를 계산하세요.
        #   ① 채울 내용: 문서별 Counter(토큰 빈도), 문서 길이 평균(avgdl), 용어별 IDF 딕셔너리 구축
        #   ② 입출력/계약: len(self.doc_freqs) == len(docs), self.avgdl > 0, self.idf: dict[str, float]
        #   ③ 확인 기준: 고유 코드(HR-305, W-202) 질의 시 해당 조항 문서가 상위 1~2위에 반환됨
        _ = math

    def search(self, query: str, k: int = 8, version_filter: Optional[str] = None) -> list[Document]:
        # TODO 3: query를 토크나이즈하고 version_filter 적용 후 BM25 점수 상위 k개 Document를 반환하세요.
        #   ① 채울 내용: Okapi BM25 점수 합산 → version_filter 일치 문서 필터링 → 점수 내림차순 상위 k개 추출
        #   ② 입출력/계약: (query: str, k: int, version_filter: Optional[str]) -> list[Document] (최대 k개)
        #   ③ 확인 기준: version_filter 지정 시 타 판본 문서 0건, 반환 원소는 모두 Document 인스턴스
        _ = (query, k, version_filter)
        raise NotImplementedError("TODO 3: KiwiBM25Retriever.search()의 BM25 점수 계산 및 상위 k개 반환을 구현하세요.")


@st.cache_resource
def build_hr_search_engine():
    # TODO 4: Kiwi 사용자 사전(원격근무, 축의금 등 도메인 복합어)을 등록하고 검색 엔진 구성을 완성하세요.
    #   ① 채울 내용: kiwi.add_user_word(...)로 사내 HR 도메인 복합어 등록 및 Parent-Child/Vector/BM25/Ranker 초기화
    #   ② 입출력/계약: () -> dict (키: parent_store, child_count, vectorstore, bm25, ranker)
    #   ③ 확인 기준: len(engine["parent_store"]) == 10 및 engine["child_count"] >= 10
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
    # TODO 5: 자식 청크 검색 결과들을 parent_id 기준 RRF(1 / (rrf_k + rank))로 합산해 부모 문단을 복원하세요.
    #   ① 채울 내용: 각 리스트별 1-based 순위(rank)로 parent_id별 RRF 점수 누적 → 내림차순 상위 top_k_parents 반환
    #   ② 입출력/계약: -> list[tuple[Document, float]] (중복 parent_id 없음, 점수 내림차순)
    #   ③ 확인 기준: len(result) <= top_k_parents 및 모든 점수가 0.0 초과
    _ = (parent_store, ranked_child_lists, top_k_parents, rrf_k)
    raise NotImplementedError("TODO 5: rrf_fuse_to_parents()의 RRF 순위 합산 및 부모 문단 복원을 구현하세요.")


def extract_cited_clauses(
    answer_text: str,
    retrieved_candidates: list[dict],
    abstained: bool,
) -> list[dict]:
    # TODO 6: 판본 별칭(v1.0<->2025, v2.0<->2027)을 정규화해 실제 인용 확정 조항만 추출하세요.
    #   ① 채울 내용: abstained=True면 [] 반환, 아니면 답변의 판본+조항 표기를 후보와 정확히 매칭(복수 판본 미특정 시 미확정)
    #   ② 입출력/계약: (answer_text: str, retrieved_candidates: list[dict], abstained: bool) -> list[dict]
    #   ③ 확인 기준: `[출처: v2.0, 제10조]`는 2027(v2.0) 1건만 귀속, 2025 구판 중복 귀속 0건
    _ = (answer_text, retrieved_candidates, abstained)
    raise NotImplementedError("TODO 6: extract_cited_clauses()의 판본 별칭 정규화 및 인용 조항 추출을 구현하세요.")


def run_hr_rag_turn(
    engine: dict,
    question: str,
    version_choice: str = "전체 (2025 + 2027)",
    search_mode: str = "Hybrid + FlashRank 2단 앙상블",
    top_k: int = 3,
    min_vec_sim: float = 0.32,
) -> dict:
    # TODO 7: 검색 모드별 보류(Abstain) 게이트 → RRF/FlashRank → ChatPromptTemplate | ChatOpenAI 답변 생성 및 인용 분리를 구현하세요.
    #   ① 채울 내용: 벡터/BM25 검색, min_vec_sim 기반 보류 판정, RRF/FlashRank 재정렬, LLM 생성, extract_cited_clauses() 호출
    #   ② 입출력/계약: -> dict (필수 키: answer, abstained, reason, cited_clauses, ambiguous_articles, retrieved_candidates, citations, usage)
    #   ③ 확인 기준: 근거 부재 시 abstained=True & ABSTAIN_MESSAGE 반환, 정상 인용 시 reason='근거 인용 완료'
    _ = (engine, question, version_choice, search_mode, top_k, min_vec_sim)
    raise NotImplementedError("TODO 7: run_hr_rag_turn()의 하이브리드 검색·보류 게이트·생성 파이프라인을 구현하세요.")


def main() -> None:
    st.set_page_config(page_title="MP-05 스타터 · HR 하이브리드 RAG 챗봇", page_icon="📘", layout="wide")
    if "mp05_starter_messages" not in st.session_state:
        st.session_state["mp05_starter_messages"] = []

    with st.sidebar:
        st.title("⚙️ HR 검색 설정 (스타터)")
        version_choice = st.selectbox("취업규칙 판본 필터", ["전체 (2025 + 2027)", "2027 개정판 (v2.0)", "2025 구판 (v1.0)"])
        search_mode = st.radio(
            "검색 파이프라인 모드",
            ["Hybrid + FlashRank 2단 앙상블", "Hybrid RRF (재정렬 없음)", "Vector 단독"],
        )
        top_k = st.slider("LLM 전달 근거 문단 수 (top_k)", 1, 5, 3)
        min_sim = st.slider("보류(Abstain) 최소 벡터 유사도", 0.10, 0.70, 0.32, 0.02)

    st.title("📘 [스타터] 넥스트핀테크 취업규칙 하이브리드 RAG 챗봇")
    engine = build_hr_search_engine()
    st.info(
        f"부모 조항 {len(engine['parent_store'])}개 / 자식 청크 {engine['child_count']}개 준비 완료 · "
        f"현재 모드: **{search_mode}**"
    )

    for msg in st.session_state["mp05_starter_messages"]:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                cited_clauses = msg.get("cited_clauses", [])
                if msg.get("abstained"):
                    st.warning(f"🛡️ 근거 부족 보류(Abstain) 작동 — {msg.get('reason', '')}")
                elif len(cited_clauses) >= 1:
                    st.success(f"✅ 근거 인용 완료 ({len(cited_clauses)}건 확정)")
                elif msg.get("reason") != "스타터 템플릿":
                    st.info(f"ℹ️ {msg.get('reason') or '직접 인용 미확정 · 검색 후보 참고'}")
            st.markdown(msg["content"])
            if msg["role"] == "assistant":
                cited_clauses = msg.get("cited_clauses", [])
                retrieved_candidates = msg.get("retrieved_candidates", [])
                st.markdown(f"**📌 답변이 실제 인용한 조항 (`cited_clauses`, {len(cited_clauses)}건)**")
                if cited_clauses:
                    for c in cited_clauses:
                        with st.expander(f"✅ [실제 인용] {c['version']} · {c['article']}"):
                            st.write(c["text"])
                else:
                    st.caption("실제 인용 확정 조항 없음 (판본 미특정 · 출처 미표기 · 보류)")
                st.markdown(f"**🔎 검색된 후보 조항 (`retrieved_candidates`, {len(retrieved_candidates)}건)**")
                for c in retrieved_candidates:
                    with st.expander(f"📄 {c['version']} · {c['article']} (Score={c['final_score']:.4f})"):
                        st.write(c["text"])

    if question := st.chat_input("취업규칙에 대해 질문해 보세요!"):
        try:
            result = run_hr_rag_turn(
                engine,
                question,
                version_choice=version_choice,
                search_mode=search_mode,
                top_k=top_k,
                min_vec_sim=min_sim,
            )
        except NotImplementedError as err:
            result = {
                "answer": f"⏸️ [미구현] {err}",
                "abstained": False,
                "reason": "스타터 템플릿",
                "cited_clauses": [],
                "ambiguous_articles": [],
                "retrieved_candidates": [],
                "citations": [],
                "usage": None,
            }
        st.session_state["mp05_starter_messages"].append({"role": "user", "content": question})
        st.session_state["mp05_starter_messages"].append(
            {
                "role": "assistant",
                "content": result["answer"],
                "abstained": result["abstained"],
                "reason": result["reason"],
                "cited_clauses": result["cited_clauses"],
                "retrieved_candidates": result["retrieved_candidates"],
                "citations": result["citations"],
            }
        )
        st.rerun()


if __name__ == "__main__":
    main()
