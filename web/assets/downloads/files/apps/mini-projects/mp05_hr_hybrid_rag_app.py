"""MP-05 강사 레퍼런스 앱 — 넥스트핀테크 사내 취업규칙 하이브리드 RAG 출처·보류 챗봇.

실행 (저장소 루트에서):
    uv run streamlit run apps/mini-projects/mp05_hr_hybrid_rag_app.py

앱 4단 구조:
  ① 코퍼스 & 이중 분할 캐시(@st.cache_resource) : Contextual 명찰 + Parent-Child + Kiwi BM25 + Vector + FlashRank
  ② 검색 파이프라인                             : Hybrid RRF(Vector + Kiwi BM25) → Parent 복원 → FlashRank 재정렬
  ③ 출처·보류 1턴 생성                          : 점수 임계값 1차 게이트 + 판본 구분 출처 인용 + 보류(Abstain)
  ④ Streamlit 화면                             : 사이드바 판본/모드/임계값 설정 · 출처 하이라이트 카드 · 토큰 지표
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

HR_SYSTEM_PROMPT = (
    "당신은 넥스트핀테크 사내 HR 헬프데스크 챗봇입니다.\n"
    "1) 반드시 아래 [참고 근거]에 명시된 사실만 근거로 한국어로 간결하고 정확하게 답하세요.\n"
    "2) 구판(2025 v1.0)과 개정판(2027 v2.0)을 절대 섞지 말고, 사용한 근거 끝에 "
    "`[출처: 파일명, 판본, 조항]` 형식으로 표기하세요.\n"
    f"3) 근거에 답이 없으면 추측하지 말고 정확히 \"{ABSTAIN_MESSAGE}\"라고만 답하세요.\n\n"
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
    """Kiwi 형태소 분석기와 조항·코드 패턴을 결합한 순수 Python Okapi BM25 검색기."""

    def __init__(self, docs: list[Document], tokenizer: Callable[[str], list[str]], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.tokenizer = tokenizer
        self.k1, self.b = k1, b
        tokenized = [tokenizer(d.page_content) for d in docs]
        self.doc_freqs = [Counter(toks) for toks in tokenized]
        self.doc_lens = [len(toks) for toks in tokenized]
        self.avgdl = sum(self.doc_lens) / max(len(docs), 1)
        df = Counter(t for toks in tokenized for t in set(toks))
        self.idf = {t: math.log(1 + (len(docs) - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query: str, k: int = 8, version_filter: Optional[str] = None) -> list[Document]:
        q_tokens = self.tokenizer(query)
        scored: list[tuple[Document, float]] = []
        for idx, tf_map in enumerate(self.doc_freqs):
            doc = self.docs[idx]
            if version_filter and doc.metadata.get("version") != version_filter:
                continue
            dl, score = self.doc_lens[idx], 0.0
            for qt in q_tokens:
                tf = tf_map.get(qt, 0)
                if tf > 0:
                    denom = tf + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                    score += self.idf.get(qt, 0.0) * (tf * (self.k1 + 1)) / denom
            if score > 0:
                scored.append((doc, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [d for d, _ in scored[:k]]


@st.cache_resource
def build_hr_search_engine():
    """부모 저장소, 자식 벡터 저장소, Kiwi BM25, FlashRank 재정렬기를 1회만 초기화해 공유합니다."""
    kiwi = Kiwi()
    for word, tag, score in [
        ("넥스트핀테크", "NNP", 10.0),
        ("코어타임", "NNG", 10.0),
        ("원격근무", "NNG", 10.0),
        ("하이브리드근무", "NNG", 10.0),
        ("자기계발비", "NNG", 10.0),
        ("수습기간", "NNG", 8.0),
    ]:
        kiwi.add_user_word(word, tag, score)

    def tokenize_kiwi_hr(text: str) -> list[str]:
        morphs = [
            tok.form.lower()
            for tok in kiwi.tokenize(text)
            if tok.tag in CONTENT_POS and (len(tok.form) >= 2 or tok.tag in {"NNG", "NNP", "VV", "VA", "SN"})
        ]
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
            "category": row["category"],
        }
        parent_store[pid] = Document(page_content=f"{header}\n{row['text']}", metadata=meta)
        for c_idx, piece in enumerate(child_splitter.split_text(row["text"])):
            child_docs.append(
                Document(page_content=f"{header}\n{piece}", metadata={**meta, "chunk_id": f"{pid}_C{c_idx:02d}"})
            )

    vectorstore = InMemoryVectorStore.from_documents(
        child_docs, OpenAIEmbeddings(model="text-embedding-3-small")
    )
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
    scores: dict[str, float] = {}
    for child_list in ranked_child_lists:
        seen: set[str] = set()
        rank = 0
        for ch in child_list:
            pid = ch.metadata["parent_id"]
            if pid in seen:
                continue
            seen.add(pid)
            rank += 1
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (rrf_k + rank)
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k_parents]
    return [(parent_store[pid], round(sc, 5)) for pid, sc in ranked if pid in parent_store]


VERSION_2025_PATTERN = re.compile(r"2025|구판|(?<![0-9A-Za-z])v1(?:\.0)?(?![0-9A-Za-z])|_v1(?![0-9A-Za-z])", re.IGNORECASE)
VERSION_2027_PATTERN = re.compile(r"2027|개정판|(?<![0-9A-Za-z])v2(?:\.0)?(?![0-9A-Za-z])|_v2(?![0-9A-Za-z])", re.IGNORECASE)


def extract_version_years(text: str) -> set[str]:
    """판본 별칭(v1.0/구판/2025 -> '2025', v2.0/개정판/2027 -> '2027')을 정규화해 추출합니다."""
    years: set[str] = set()
    if VERSION_2025_PATTERN.search(text):
        years.add("2025")
    if VERSION_2027_PATTERN.search(text):
        years.add("2027")
    return years


def extract_citation_audit(
    answer_text: str,
    retrieved_candidates: list[dict],
    abstained: bool,
) -> tuple[list[dict], list[str]]:
    """답변 내 [출처: ...] 또는 본문 조항 언급을 판본 별칭 정규화로 대조해
    (실제 인용 확정 조항 목록, 판본 미특정 모호 조항 목록)을 반환합니다.
    """
    if abstained or not retrieved_candidates:
        return [], []

    citation_blocks = re.findall(r"\[출처\s*:([^\]]+)\]", answer_text)
    if citation_blocks:
        segments: list[str] = []
        for block in citation_blocks:
            segments.extend(part.strip() for part in re.split(r"[;\n/]+", block) if part.strip())
    else:
        segments = [part.strip() for part in re.split(r"[\n]+|(?<=[.!?。])\s+", answer_text) if part.strip()]

    versions_by_article: dict[str, set[str]] = {}
    for cand in retrieved_candidates:
        article_code = cand["article"].split("(")[0].strip()
        cand_years = extract_version_years(f"{cand.get('version', '')} {cand.get('source_file', '')}")
        cand_year = "2027" if "2027" in cand_years else "2025"
        versions_by_article.setdefault(article_code, set()).add(cand_year)

    cited: list[dict] = []
    seen_pids: set[str] = set()
    ambiguous_articles: list[str] = []

    for cand in retrieved_candidates:
        pid = cand["parent_id"]
        if pid in seen_pids:
            continue
        article_code = cand["article"].split("(")[0].strip()
        art_pattern = rf"(?<![0-9A-Za-z가-힣]){re.escape(article_code)}(?![0-9A-Za-z의])"
        cand_years = extract_version_years(f"{cand.get('version', '')} {cand.get('source_file', '')}")
        cand_year = "2027" if "2027" in cand_years else "2025"
        has_multiple_versions = len(versions_by_article.get(article_code, set())) > 1

        matched = False
        saw_ambiguous = False
        for seg in segments:
            if not re.search(art_pattern, seg):
                continue
            seg_years = extract_version_years(seg)
            if cand["source_file"] in seg or cand_year in seg_years:
                matched = True
                break
            if not seg_years:
                if not has_multiple_versions:
                    matched = True
                    break
                saw_ambiguous = True

        if matched:
            seen_pids.add(pid)
            cited.append(cand)
        elif saw_ambiguous and article_code not in ambiguous_articles:
            ambiguous_articles.append(article_code)

    # 동일 조항이 다른 세그먼트에서 판본 확정된 경우 모호 목록에서 제거
    cited_article_codes = {c["article"].split("(")[0].strip() for c in cited}
    ambiguous_articles = [code for code in ambiguous_articles if code not in cited_article_codes]
    return cited, ambiguous_articles


def extract_cited_clauses(
    answer_text: str,
    retrieved_candidates: list[dict],
    abstained: bool,
) -> list[dict]:
    """답변 내 판본·조항 인용과 고유하게 일치하는 실제 인용 확정 조항만 반환합니다."""
    cited, _ = extract_citation_audit(answer_text, retrieved_candidates, abstained)
    return cited


def run_hr_rag_turn(
    engine: dict,
    question: str,
    version_choice: str = "전체 (2025 + 2027)",
    search_mode: str = "Hybrid + FlashRank 2단 앙상블",
    top_k: int = 3,
    min_vec_sim: float = 0.32,
) -> dict:
    """활성 검색 모드별 검색·보류 게이트 → 부모 문단 복원 → 출처·보류 생성 및 후보/실인용 분리."""
    version_filter = None if version_choice.startswith("전체") else version_choice
    filter_fn = (lambda d: d.metadata.get("version") == version_filter) if version_filter else None

    vec_scored = engine["vectorstore"].similarity_search_with_score(question, k=8, filter=filter_fn)
    best_vec_sim = round(float(vec_scored[0][1]), 4) if vec_scored else 0.0
    vec_children = [doc for doc, _ in vec_scored]

    # 활성 검색 모드에 맞춰 보류(Abstain) 게이트를 해당 모드의 활성 검색 결과만 기준으로 판정
    if search_mode == "Vector 단독":
        if not vec_scored or best_vec_sim < min_vec_sim:
            return {
                "answer": ABSTAIN_MESSAGE,
                "abstained": True,
                "reason": f"[Vector 단독] 최고 벡터 유사도({best_vec_sim:.4f}) < 기준({min_vec_sim})",
                "cited_clauses": [],
                "ambiguous_articles": [],
                "retrieved_candidates": [],
                "citations": [],
                "usage": None,
            }
        fused = rrf_fuse_to_parents(engine["parent_store"], [vec_children], top_k_parents=6)
    else:
        bm25_children = engine["bm25"].search(question, k=8, version_filter=version_filter)
        if (not vec_scored or best_vec_sim < min_vec_sim) and not bm25_children:
            return {
                "answer": ABSTAIN_MESSAGE,
                "abstained": True,
                "reason": f"[{search_mode}] 최고 벡터 유사도({best_vec_sim:.4f}) < 기준({min_vec_sim}) 및 Kiwi BM25 미적중",
                "cited_clauses": [],
                "ambiguous_articles": [],
                "retrieved_candidates": [],
                "citations": [],
                "usage": None,
            }
        fused = rrf_fuse_to_parents(engine["parent_store"], [vec_children, bm25_children], top_k_parents=6)

    cand_docs = [doc for doc, _ in fused]
    rrf_map = {doc.metadata["parent_id"]: sc for doc, sc in fused}

    if search_mode == "Hybrid + FlashRank 2단 앙상블" and cand_docs:
        passages = [{"id": i, "text": d.page_content, "meta": d.metadata} for i, d in enumerate(cand_docs)]
        rerank_raw = engine["ranker"].rerank(RerankRequest(query=question, passages=passages))
        fr_order = [cand_docs[int(r["id"])] for r in rerank_raw]
        ens_scores: dict[str, float] = {}
        for rank_list, weight in ((cand_docs, 1.5), (fr_order, 1.0)):
            for rank, d in enumerate(rank_list, start=1):
                pid = d.metadata["parent_id"]
                ens_scores[pid] = ens_scores.get(pid, 0.0) + weight / (10 + rank)
        ranked_pids = sorted(ens_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        final_pairs = [(engine["parent_store"][pid], round(sc, 4)) for pid, sc in ranked_pids]
    else:
        final_pairs = fused[:top_k]

    context = "\n\n---\n\n".join(doc.page_content for doc, _ in final_pairs)
    prompt = ChatPromptTemplate.from_messages([("system", HR_SYSTEM_PROMPT), ("human", "{question}")])
    llm = ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0.0)
    message = (prompt | llm).invoke({"context": context, "question": question})
    answer_text = str(message.content)
    abstained = ABSTAIN_MESSAGE[:20] in answer_text

    retrieved_candidates = [
        {
            "parent_id": d.metadata["parent_id"],
            "source_file": d.metadata["source_file"],
            "version": d.metadata["version"],
            "article": d.metadata["article"],
            "rrf_score": rrf_map.get(d.metadata["parent_id"], 0.0),
            "final_score": sc,
            "text": d.page_content,
        }
        for d, sc in final_pairs
    ]
    cited_clauses, ambiguous_articles = extract_citation_audit(answer_text, retrieved_candidates, abstained)
    if abstained:
        reason = "근거 부족 보류"
    elif cited_clauses:
        reason = "근거 인용 완료"
    elif ambiguous_articles:
        reason = f"직접 인용 미확정 · 검색 후보 참고 (판본 미특정: {', '.join(ambiguous_articles)})"
    else:
        reason = "직접 인용 미확정 · 검색 후보 참고"
    return {
        "answer": answer_text,
        "abstained": abstained,
        "reason": reason,
        "cited_clauses": cited_clauses,
        "ambiguous_articles": ambiguous_articles,
        "retrieved_candidates": retrieved_candidates,
        "citations": cited_clauses,
        "usage": message.usage_metadata,
    }


def main() -> None:
    st.set_page_config(page_title="MP-05 · 사내 취업규칙 하이브리드 RAG 챗봇", page_icon="📘", layout="wide")
    if "mp05_messages" not in st.session_state:
        st.session_state["mp05_messages"] = []
        st.session_state["mp05_last_usage"] = None

    with st.sidebar:
        st.title("⚙️ HR 하이브리드 검색 설정")
        version_choice = st.selectbox(
            "취업규칙 판본 필터",
            ["전체 (2025 + 2027)", "2027 개정판 (v2.0)", "2025 구판 (v1.0)"],
        )
        search_mode = st.radio(
            "검색 파이프라인 모드",
            ["Hybrid + FlashRank 2단 앙상블", "Hybrid RRF (재정렬 없음)", "Vector 단독"],
        )
        top_k = st.slider("LLM 전달 근거 문단 수 (top_k)", 1, 5, 3)
        min_sim = st.slider("답변 보류 기준 · 벡터 유사도 하한", 0.10, 0.70, 0.32, 0.02)
        st.divider()
        usage = st.session_state["mp05_last_usage"]
        st.metric("직전 턴 총 토큰", usage["total_tokens"] if usage else 0)
        if st.button("🗑️ 대화 기록 초기화", use_container_width=True):
            st.session_state["mp05_messages"] = []
            st.session_state["mp05_last_usage"] = None
            st.rerun()

    st.title("📘 넥스트핀테크 취업규칙 하이브리드 RAG 출처·보류 챗봇")
    st.caption("Kiwi 형태소 BM25 + Vector(RRF) → Parent-Child 문맥 복원 → FlashRank 2단 앙상블 → 구판/개정판 출처 인용 & 보류")

    engine = build_hr_search_engine()
    st.info(
        f"색인 준비 완료: 부모 조항 {len(engine['parent_store'])}개 / 자식 청크 {engine['child_count']}개 · "
        f"현재 모드: **{search_mode}** · 판본 필터: **{version_choice}**"
    )

    for msg in st.session_state["mp05_messages"]:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                cited_clauses = msg.get("cited_clauses", [])
                ambiguous_articles = msg.get("ambiguous_articles", [])
                if msg.get("abstained"):
                    st.warning(f"🛡️ 근거 부족으로 답변 보류(Abstain) — {msg.get('reason', '')}")
                elif len(cited_clauses) >= 1:
                    st.success(f"✅ 근거 인용 완료 ({len(cited_clauses)}건 확정)")
                else:
                    st.info(f"ℹ️ {msg.get('reason') or '직접 인용 미확정 · 검색 후보 참고'}")
            st.markdown(msg["content"])

            if msg["role"] == "assistant":
                cited_clauses = msg.get("cited_clauses", [])
                ambiguous_articles = msg.get("ambiguous_articles", [])
                retrieved_candidates = msg.get("retrieved_candidates", [])
                cited_pids = {c["parent_id"] for c in cited_clauses}

                st.markdown(f"**📌 답변이 실제 인용한 조항 (`cited_clauses`, {len(cited_clauses)}건)**")
                if cited_clauses:
                    for c in cited_clauses:
                        badge = "🟢 2027 개정판" if "2027" in c["version"] else "🟡 2025 구판"
                        with st.expander(
                            f"✅ [실제 인용] {badge} · {c['article']} ({c['source_file']})"
                        ):
                            st.write(c["text"])
                elif ambiguous_articles:
                    st.caption(
                        f"판본 미특정(후보 참조): {', '.join(ambiguous_articles)} — 복수 판본 조항에 판본 표기가 없어 아래 검색 후보를 참고하세요."
                    )
                else:
                    st.caption("실제 인용 확정 조항 없음 (근거 부족으로 답변 보류 또는 출처 미표기)")

                st.markdown(f"**🔎 검색된 후보 조항 (`retrieved_candidates`, {len(retrieved_candidates)}건)**")
                if retrieved_candidates:
                    for c in retrieved_candidates:
                        badge = "🟢 2027 개정판" if "2027" in c["version"] else "🟡 2025 구판"
                        tag = "✅ 인용됨" if c["parent_id"] in cited_pids else "참고 후보"
                        with st.expander(
                            f"[{tag}] {badge} · {c['article']} ({c['source_file']}) | "
                            f"RRF={c['rrf_score']:.4f} · Score={c['final_score']:.4f}"
                        ):
                            st.write(c["text"])
                else:
                    st.caption("검색된 후보 조항 없음 (1차 보류 게이트 차단)")

    sample = st.selectbox("비교할 질문", [
        "2027년 개정판 기준 원격근무는 주 몇 회이고, 예외로 출근해야 하는 직원은 누구인가요?",
        "2025년 구판과 2027년 개정판의 HR-305 본인 결혼 휴가와 축의금 차이를 비교해 주세요.",
        "사내 헬스장 무료 PT는 월 몇 회까지 지원되나요?",
    ])
    question = st.chat_input("취업규칙에 대해 직접 질문해 보세요.")
    if st.button("선택한 질문 보내기", key="send_sample"):
        question = sample

    if question:
        result = run_hr_rag_turn(
            engine,
            question,
            version_choice=version_choice,
            search_mode=search_mode,
            top_k=top_k,
            min_vec_sim=min_sim,
        )
        st.session_state["mp05_messages"].append({"role": "user", "content": question})
        st.session_state["mp05_messages"].append(
            {
                "role": "assistant",
                "content": result["answer"],
                "abstained": result["abstained"],
                "reason": result["reason"],
                "cited_clauses": result["cited_clauses"],
                "ambiguous_articles": result.get("ambiguous_articles", []),
                "retrieved_candidates": result["retrieved_candidates"],
                "citations": result["citations"],
            }
        )
        st.session_state["mp05_last_usage"] = result["usage"]
        st.rerun()


if __name__ == "__main__":
    main()
