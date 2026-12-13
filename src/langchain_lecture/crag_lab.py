"""자기교정 RAG(CRAG) 실습 공용 모듈(crag_lab): Unit 05-09~12 · 06-07 · 06-09/10 · apps/unit-05가 함께 씁니다.

05-09에서 처음 만든 ``resolve_target_version``이 05-10 · 05-11 · 05-12 · 06-07에서 다섯 번 넘게 복사되고,
05-11(242줄)·05-12(270줄) 셀이 거의 같은 코드를 다시 쓰던 문제를 없애기 위해 한 곳에 모았습니다.

    from langchain_lecture.crag_lab import resolve_target_version, build_crag_graph, make_init_state, run_crag

그래프 변형(variant)
- ``"u05_10"`` : analyze_target → retrieve(k=2) → grade_docs → END            (근거 판정 2단계까지)
- ``"u05_11"`` : + rewrite_query 순환 재검색(최대 max_retries) → generate / 근거 없음 종료
- ``"u05_12"`` : + abstain_response(보류) 6노드 완성형 · AMBIGUOUS 양쪽 판본 검색 · 검증된 출처 자동 첨부
- ``"eval_v2"``: Unit 06-07 평가용 개정판 — analyze 단계를 retrieve 안에 통합, 재검색 k=min(4, 후보 수),
                  보류 문장은 표준 1문장으로 고정하고 미확보 항목 등은 ``abstain_metadata``로 분리(자동 채점 호환)
"""

from __future__ import annotations

import operator
import re
from dataclasses import dataclass
from datetime import date
from typing import Annotated, Any, Dict, List, Literal, Optional, Tuple

from langchain_core.documents import Document
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

__all__ = [
    "POLICY_EFFECTIVE_DATE",
    "STANDARD_ABSTAIN_MESSAGE",
    "CRAG_VARIANTS",
    "resolve_target_version",
    "extract_target_model",
    "extract_explicit_version",
    "extract_purchase_date",
    "guard_extracted_target",
    "resolve_version_from_question",
    "build_chroma_filter",
    "QueryTarget",
    "GradeDocument",
    "AspectQuote",
    "EvidenceSufficiency",
    "verify_aspect_sufficiency",
    "RewrittenQuery",
    "_doc_key",
    "merge_unique_docs",
    "CRAGBaseState",
    "CRAGChains",
    "make_chains",
    "make_init_state",
    "build_crag_graph",
    "run_crag",
]

POLICY_EFFECTIVE_DATE = "2026-09-01"
"""프레시마켓 P100 개정약관(v2.0) 시행일. 이 날짜 이전 주문은 구약관(v1.0)을 적용합니다."""

STANDARD_ABSTAIN_MESSAGE = "제공된 문서에서 확인할 수 없어 답변을 보류합니다. 자세한 사항은 고객행복센터로 문의해 주세요."
"""Unit 06 자동 채점(보류 화이트리스트) 계약을 통과하는 표준 보류 문장(eval_v2 · gate_lab 공통)."""

CRAG_VARIANTS: tuple[str, ...] = ("u05_10", "u05_11", "u05_12", "eval_v2")

# ---------------------------------------------------------------------------
# 1. 판본 결정 — 날짜 비교는 LLM 암산이 아니라 Python 문자열 비교로 100% 결정론적으로!
# ---------------------------------------------------------------------------


def _is_valid_ymd(d: str) -> bool:
    try:
        date.fromisoformat(d)
        return True
    except ValueError:
        return False


def resolve_target_version(explicit_version: str, purchase_date: Optional[str]) -> Tuple[str, str]:
    """명시 판본을 최우선으로, 없으면 주문 시점의 달력 유효성을 확인한 뒤 시행일(2026-09-01)과 비교해 판본을 정합니다.

    명시 판본과 주문일 충돌 시 명시 판본 우선은 이 실습의 도메인 정책입니다.
    ISO 날짜 문자열(``YYYY-MM-DD``)은 달력 유효성 검증 후 사전순 비교(``<``)로 결정론적으로 판정하며,
    ``2026-02-31``·``2026-13`` 같은 무효 날짜는 날짜 미기재(``None``)와 구별해 ``"INVALID_DATE"``로 재확인을 요청합니다.

    Args:
        explicit_version: ``"v1.0"`` · ``"v2.0"`` · ``"BOTH"`` · ``"NONE"`` (``QueryTarget.explicit_version``)
        purchase_date: ``"YYYY-MM-DD"`` · ``"YYYY-MM"`` · ``"YYYY"`` · None (``QueryTarget.purchase_date``)

    Returns:
        ``(판본, 판정 근거 한 줄)`` — 판본은 ``"v1.0"`` · ``"v2.0"`` · ``"AMBIGUOUS"`` · ``"INVALID_DATE"`` 중 하나

    Example:
        >>> resolve_target_version("NONE", "2026-08-31")[0]
        'v1.0'
        >>> resolve_target_version("NONE", "2026")[0]
        'AMBIGUOUS'
        >>> resolve_target_version("NONE", "2026-02-31")[0]
        'INVALID_DATE'
    """
    if explicit_version in ("v1.0", "v2.0"):
        return explicit_version, f"명시 판본({explicit_version}) 우선 적용"
    if explicit_version == "BOTH":
        return "AMBIGUOUS", "구약관·개정약관 비교 질문 -> 양쪽 판본(v1.0/v2.0) 병행 확인"

    if purchase_date is not None and purchase_date.strip():
        d = purchase_date.strip()
        # 1) YYYY-MM-DD 전체 일자 형식: 실제 달력 날짜 유효성 먼저 확인
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
            if not _is_valid_ymd(d):
                return "INVALID_DATE", f"유효하지 않은 주문일({d}) -> 주문 시점 재확인 필요"
            if d < POLICY_EFFECTIVE_DATE:
                return "v1.0", f"주문일({d}) < 시행일({POLICY_EFFECTIVE_DATE}) -> 구약관 v1.0"
            return "v2.0", f"주문일({d}) >= 시행일({POLICY_EFFECTIVE_DATE}) -> 개정약관 v2.0"
        # 2) YYYY-MM 연월 형식: 연·월(01~12) 유효성 먼저 확인
        if re.fullmatch(r"\d{4}-\d{2}", d):
            if not (int(d[:4]) >= 1 and 1 <= int(d[5:7]) <= 12):
                return "INVALID_DATE", f"유효하지 않은 주문월({d}) -> 주문 시점 재확인 필요"
            if d < POLICY_EFFECTIVE_DATE[:7]:
                return "v1.0", f"주문월({d}) < 시행월({POLICY_EFFECTIVE_DATE[:7]}) -> 구약관 v1.0"
            return "v2.0", f"주문월({d}) >= 시행월({POLICY_EFFECTIVE_DATE[:7]}) -> 개정약관 v2.0"
        # 3) YYYY 연도 단독: 2026년 월 미상이면 억지로 단정하지 않고 AMBIGUOUS로 분류합니다!
        if re.fullmatch(r"\d{4}", d) and int(d) >= 1:
            if d < "2026":
                return "v1.0", f"주문연도({d}) < 2026 -> 구약관 v1.0"
            if d > "2026":
                return "v2.0", f"주문연도({d}) > 2026 -> 개정약관 v2.0"
            return "AMBIGUOUS", "2026년 월 미상 -> 시행일(2026-09-01) 전후 판별 불가 (v1.0/v2.0 병행 확인 필요)"
        return "INVALID_DATE", f"형식 오류 주문 시점({d}) -> 주문 시점 재확인 필요"

    return "v2.0", "주문일·판본 미명시 -> 현행 개정약관 v2.0 기본 적용"


_P100_WORDS = ("P100", "프레시패스", "P형", "새벽배송")
_B200_WORDS = ("B200", "베이직", "B형", "일반택배")
_V1_WORDS = ("v1.0", "구약관", "구판")
_V2_WORDS = ("v2.0", "개정약관", "개정판", "최신", "현행")


def extract_target_model(question: str) -> str:
    """(LLM 없이) 질문 속 별칭 단어로 배송 등급을 고릅니다: ``"P100"`` · ``"B200"`` · ``"ANY"``(둘 다/없음)."""
    q = question.upper()
    has_p = any(w.upper() in q for w in _P100_WORDS)
    has_b = any(w.upper() in q for w in _B200_WORDS)
    if has_p and not has_b:
        return "P100"
    if has_b and not has_p:
        return "B200"
    return "ANY"


def extract_explicit_version(question: str) -> str:
    """(LLM 없이) 질문에 판본을 직접 적었는지 확인합니다: ``"v1.0"`` · ``"v2.0"`` · ``"BOTH"``(비교 질문) · ``"NONE"``."""
    q = question.lower()
    has_v1 = any(w.lower() in q for w in _V1_WORDS)
    has_v2 = any(w.lower() in q for w in _V2_WORDS)
    if has_v1 and has_v2:
        return "BOTH"
    if has_v1:
        return "v1.0"
    if has_v2:
        return "v2.0"
    return "NONE"


def extract_purchase_date(question: str) -> Optional[str]:
    """(LLM 없이) 질문 속 절대 주문 시점을 ``YYYY-MM-DD`` · ``YYYY-MM`` · ``YYYY`` 중 하나로 정규화합니다(없으면 None).

    ``"2026년 8월 31일"`` → ``"2026-08-31"``, ``"2026년 10월"`` → ``"2026-10"``, ``"2025년"`` → ``"2025"``.
    '반나절', '1년 이내' 같은 상대 기간은 날짜로 보지 않으며, 무효 숫자(예: ``2026-02-31``, ``2026-13``)도 원형 그대로
    넘겨 ``resolve_target_version``이 ``"INVALID_DATE"``로 걸러내게 합니다.
    """
    m = re.search(r"(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일", question)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m = re.search(r"(?<!\d)(\d{4})[-./](\d{1,2})[-./](\d{1,2})(?!\d)", question)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m = re.search(r"(\d{4})\s*년\s*(\d{1,2})\s*월", question)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}"
    m = re.search(r"(?<!\d)(\d{4})[-./](\d{1,2})(?!\d)", question)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}"
    m = re.search(r"(?<!\d)(20\d{2})(?:\s*년|\b)", question)
    if m:
        return m.group(1)
    return None


def guard_extracted_target(
    question: str,
    explicit_version: str,
    purchase_date: Optional[str],
) -> Tuple[str, Optional[str]]:
    """원문과 LLM 추출 결과를 교차 대조해, 원문에 없는 월·일이나 명시 판본이 임의로 채워지지 않게 잠급니다(05-12).

    - 원문에 약관 판본 단어가 없으면 ``explicit_version``을 ``"NONE"``으로 고정하고, 양쪽 판본 단어가 함께 있으면 ``"BOTH"``로 둡니다.
    - 원문에 연도(예: ``"2026년"``)만 있고 월·일 표현이 없는데 추출기가 ``"2026-01-01"``처럼 임의 월·일을 채우면
      원문 단위(``"2026"``)로 되돌려 한쪽 약관으로 오확정되는 사고를 원천 차단합니다.
    """
    raw_exp = extract_explicit_version(question)
    safe_exp = raw_exp if raw_exp in ("v1.0", "v2.0", "BOTH") else "NONE"

    raw_date = extract_purchase_date(question)
    if raw_date is not None:
        return safe_exp, raw_date
    if not re.search(r"\b\d{4}\b|\d{4}\s*년", question):
        return safe_exp, None
    if not re.search(r"\d{1,2}\s*월|\d{4}\s*[-./]\s*\d{1,2}", question):
        m_yr = re.search(r"\b(20\d{2})\b", question)
        if m_yr:
            return safe_exp, m_yr.group(1)
    return safe_exp, purchase_date


def resolve_version_from_question(question: str) -> str:
    """(LLM 없이) 질문 문자열만으로 적용 판본을 정합니다: ``"v1.0"`` · ``"v2.0"`` · ``"AMBIGUOUS"``.

    05-09의 ``resolve_target_version`` 규칙을 그대로 재사용하므로, 06-09/10 후보 검색기에서
    ``"2026" in q → v2.0`` 같은 키워드 땜질(05-09 AMBIGUOUS 규칙과 모순) 없이 같은 판정을 냅니다.
    구약관·개정약관을 **둘 다** 언급한 비교 질문은 양쪽 판본이 모두 필요하므로 ``"AMBIGUOUS"``입니다.
    """
    explicit = extract_explicit_version(question)
    if explicit == "BOTH":
        return "AMBIGUOUS"
    version, _rule = resolve_target_version(explicit, extract_purchase_date(question))
    return version


def build_chroma_filter(target_model: str, target_version: str) -> Optional[Dict[str, Any]]:
    """판별된 배송 등급·판본으로 Chroma 메타데이터 ``where`` 필터를 만듭니다(Chroma 다중 조건은 ``$and``).

    - 등급+판본 확정 → ``{"$and": [{"product_model": ..}, {"version": ..}]}``
    - AMBIGUOUS(2026년 월 미상) → 등급만 고정해 v1.0/v2.0을 함께 검색
    - 등급 미상(ANY) → 판본만 고정하거나 필터 없음(None)
    """
    if target_model in ("P100", "B200"):
        if target_version in ("v1.0", "v2.0"):
            return {"$and": [{"product_model": target_model}, {"version": target_version}]}
        return {"product_model": target_model}
    if target_version in ("v1.0", "v2.0"):
        return {"version": target_version}
    return None


# ---------------------------------------------------------------------------
# 2. 구조화 출력 스키마 4종
# ---------------------------------------------------------------------------


class QueryTarget(BaseModel):
    """질문에서 배송 등급·명시 판본·주문 시점·필수 하위 질문을 뽑는 구조화 스키마(05-09)."""

    target_model: Literal["P100", "B200", "ANY"] = Field(
        description="'P형'/'프레시패스'/'새벽배송'/'P100' 표현이 하나라도 있으면 반드시 'P100'! 'B형'/'베이직'/'일반택배'/'B200'이면 'B200', 단서가 전혀 없을 때만 'ANY'"
    )
    explicit_version: Literal["v1.0", "v2.0", "NONE"] = Field(
        default="NONE",
        description="구약관/구판/v1.0 명시 시 'v1.0', 개정약관/개정판/최신/현행/v2.0 명시 시 'v2.0', 그 외 'NONE'",
    )
    purchase_date: Optional[str] = Field(
        default=None,
        description="절대 주문 시점을 YYYY-MM-DD, YYYY-MM, YYYY 중 하나로 정규화. 상대 기간('반나절', '1년 이내')이나 미상은 None",
    )
    required_aspects: List[str] = Field(
        default_factory=list,
        description="답변에 반드시 근거가 필요한 모든 필수 하위 질문 목록(복합 질문은 빠짐없이 분리)",
    )
    rationale: str = Field(description="등급·판본·하위 질문 해석 근거 한 줄")


class GradeDocument(BaseModel):
    """1단계: 문단 1개가 필수 하위 항목 중 하나 이상(부분 근거 포함)을 뒷받침하는지 판정(05-10)."""

    answers_question: bool = Field(
        description="이 문단이 필수 하위 항목 중 하나 이상에 직접 답할 사실 근거(동의어·부분 근거 포함)를 담고 있으면 True, 무관하면 False"
    )
    covered_aspects: List[str] = Field(default_factory=list, description="이 문단이 직접 근거를 제공하는 하위 항목")
    reason: str = Field(description="채택 또는 탈락 사유 한 줄")


class AspectQuote(BaseModel):
    """하위 질문 1건과 이를 직접 뒷받침하는 문단 원문 인용구 쌍(05-10 오판 방지용)."""

    aspect: str = Field(description="충족된 필수 하위 항목 이름(required_aspects 원문 그대로)")
    quote: str = Field(description="해당 하위 항목을 직접 뒷받침하는 문단 내 원문 인용구(품질보증 문구를 반품 기한 근거로 전용 금지)")


class EvidenceSufficiency(BaseModel):
    """2단계: 채택 문단 **집합 전체**가 모든 필수 하위 항목을 빠짐없이 덮는지 판정(05-10)."""

    covered_aspects: List[str] = Field(default_factory=list, description="채택 문단 집합에서 근거가 확인된 필수 하위 항목")
    missing_aspects: List[str] = Field(default_factory=list, description="채택 문단 집합 전체에도 근거가 없는 필수 하위 항목")
    aspect_quotes: List[AspectQuote] = Field(
        default_factory=list,
        description="covered_aspects 각 항목별 문단 내 직접 인용구 목록",
    )
    is_sufficient: bool = Field(description="missing_aspects가 비어 있고 모든 하위 항목이 충족되면 True, 하나라도 비면 False")
    reason: str = Field(description="집합 충분성 판정 사유 한 줄")


def _asks_return_period(aspect: str) -> bool:
    return "반품" in aspect and any(word in aspect for word in ("기한", "며칠", "일수", "기간"))


# 약관의 표 행과 본문 문장에서 반품 정책과 그 일수를 같은 구절로 찾습니다.
_RETURN_PERIOD = re.compile(
    r"(?:단순\s*변심[^.\n]{0,45}?반품|반품\s*(?:신청\s*)?기한)"
    r"(?:은|는|이|을|\s|접수|신청|가능|기한|상품|수령일|수령|일로부터|로부터|후|[:：])*?"
    r"(\d+)\s*일(?:\s*이내)?"
)


def _return_period_sources(docs: List[Document]) -> Dict[str, Tuple[str, Document]]:
    sources = {}
    for doc in docs:
        match = _RETURN_PERIOD.search(" ".join(doc.page_content.split()))
        if match:
            sources[doc.metadata.get("version", "")] = (match.group(1), doc)
    return sources


def _policy_evidence_ok(aspect: str, quote_or_text: str, doc_context: Optional[str] = None) -> Tuple[bool, str]:
    ctx = doc_context if doc_context is not None else quote_or_text
    if _asks_return_period(aspect):
        if not _RETURN_PERIOD.search(quote_or_text):
            return False, f"'{aspect}' 직접 근거(단순 변심 반품 기한·일수) 부재 — 품질보증 문구 전용 차단"
    if ("품질보증" in aspect or "보증 기간" in aspect or "보증기간" in aspect) and not (
        "품질보증" in quote_or_text or "보증 기간" in quote_or_text or "보증기간" in quote_or_text
    ):
        return False, f"'{aspect}' 직접 근거(품질보증 기간) 부재"
    if "보냉백" in aspect:
        if "보냉백" not in ctx or not any(word in quote_or_text for word in ("보냉백", "회수", "미주문")):
            return False, f"'{aspect}' 직접 근거(보냉백) 부재"
        if ("경과" in aspect or "미주문" in aspect) and not any(k in quote_or_text for k in ("미주문", "30일", "지원하지 않", "미지원")):
            return False, f"'{aspect}' 직접 근거(미주문 경과 일수) 부재"
    if ("해동" in aspect or "상온" in aspect) and not ("상온" in quote_or_text or "해동" in quote_or_text):
        return False, f"'{aspect}' 직접 근거(상온 방치·해동) 부재"
    if ("무료" in aspect and "배송" in aspect) and not ("무료" in quote_or_text and "원" in quote_or_text):
        return False, f"'{aspect}' 직접 근거(무료 배송 금액) 부재"
    return True, "통과"


def verify_aspect_sufficiency(
    required_aspects: List[str],
    suff: EvidenceSufficiency,
    docs: List[Document],
) -> Tuple[List[str], List[str], bool, str]:
    """하위 질문별로 문단 내 직접 인용구와 정책 항목 키워드를 교차 검증해 오판(예: 보증 1년 → 반품 기한)을 차단합니다(05-10).

    Returns:
        ``(covered_aspects, missing_aspects, is_sufficient, reason)``
    """
    norm_docs = [" ".join(d.page_content.split()) for d in docs]
    covered, missing = [], []
    for aspect in required_aspects:
        # 한 인용구가 실제 문단 하나에 존재하고 그 구절이 해당 정책을 설명해야 합니다.
        quotes = [" ".join(pair.quote.split()) for pair in suff.aspect_quotes if pair.aspect == aspect]
        cited = any(
            quote and quote in doc and _policy_evidence_ok(aspect, quote, doc)[0]
            for quote in quotes for doc in norm_docs
        )
        if cited and aspect not in suff.missing_aspects:
            covered.append(aspect)
        else:
            missing.append(aspect)
    sufficient = bool(required_aspects) and not missing and suff.is_sufficient
    reason = suff.reason if not missing else f"직접 인용을 확인할 수 없는 항목: {missing}"
    return covered, missing, sufficient, reason


class RewrittenQuery(BaseModel):
    """등급·판본 조건을 보존하면서 부족한 하위 항목만 이용가이드 공식 용어로 바꾼 재검색어(05-11)."""

    rewritten_query: str = Field(
        description="대상 등급(P100/B200)과 판본(v1.0/v2.0)을 반드시 포함하고 부족한 하위 항목을 이용가이드 공식 용어로 바꾸어 작성한 검색어"
    )
    strategy: str = Field(description="재작성 전략 한 줄 설명")


# ---------------------------------------------------------------------------
# 3. 리듀서와 상태 스키마
# ---------------------------------------------------------------------------


def _doc_key(doc: Document) -> Tuple[str, str, Any, str]:
    """Document는 dict 메타데이터를 품고 있어 set()에 바로 못 넣으므로, 중복 판정용 해시 가능한 튜플 키를 만듭니다.

    ``(chunk_id, source_file, page_num, 본문 앞 80자)``
    """
    m = doc.metadata
    return (
        str(m.get("chunk_id") or ""),
        str(m.get("source_file", "")),
        m.get("page_num", ""),
        doc.page_content[:80],
    )


def merge_unique_docs(existing: Optional[List[Document]], new: Optional[List[Document]]) -> List[Document]:
    """기존 채택 문단을 버리지 않고 새 문단을 **중복 없이** 뒤에 붙입니다(LangGraph 커스텀 리듀서로도 사용).

    ``Annotated[List[Document], merge_unique_docs]``로 상태 필드에 걸어 두면, 노드가 이번 라운드에 새로 통과한
    문단만 반환해도 LangGraph가 자동으로 누적 병합합니다(1차 1쪽 + 2차 3쪽 → 1쪽·3쪽 모두 보존).
    """
    merged = list(existing or [])
    seen = {_doc_key(d) for d in merged}
    for doc in new or []:
        key = _doc_key(doc)
        if key not in seen:
            merged.append(doc)
            seen.add(key)
    return merged


class CRAGBaseState(TypedDict):
    """CRAG 그래프 공통 상태. ``filtered_docs``는 ``merge_unique_docs`` 리듀서로 라운드마다 누적됩니다."""

    question: str  # 사용자 원본 질문(끝까지 바뀌지 않음)
    search_query: str  # 이번 라운드 검색어(재작성되면 바뀜)
    target_model: str  # P100 / B200 / ANY
    target_version: str  # v1.0 / v2.0 / AMBIGUOUS
    purchase_date: Optional[str]
    target_rationale: str
    required_aspects: List[str]  # 답해야 할 필수 하위 질문
    docs: List[Document]  # 이번 라운드 검색 결과(덮어쓰기)
    filtered_docs: Annotated[List[Document], merge_unique_docs]  # 누적 채택 문단(리듀서 병합)
    covered_aspects: List[str]
    missing_aspects: List[str]
    sufficiency_reason: str
    grade: str  # sufficient / insufficient
    grade_logs: Annotated[List[Dict[str, Any]], operator.add]  # 라운드별 문단 판정 기록(누적)
    round_pages: Annotated[List[Dict[str, Any]], operator.add]  # 라운드별 채택 쪽수 변화(누적)
    retry_count: int
    max_retries: int
    rewrite_strategy: str
    answer: str
    outcome: str  # generated / abstained ("" = u05_10 판정만 / u05_11 근거 없음 종료)
    abstain_metadata: Optional[Dict[str, Any]]  # eval_v2: 보류 사유 구조화 정보(답변 본문과 분리)
    visited_nodes: Annotated[List[str], operator.add]  # 방문 경로(누적)


def make_init_state(question: str, **overrides: Any) -> Dict[str, Any]:
    """그래프 첫 입력 dict를 빈 값으로 한 번에 채워 줍니다(20줄짜리 초기 상태 리터럴 대신 1줄).

    Example:
        >>> state = make_init_state("2026년 10월에 주문한 프레시패스 P100 ...", max_retries=1)
    """
    state: Dict[str, Any] = {
        "question": question,
        "search_query": question,
        "target_model": "",
        "target_version": "",
        "purchase_date": None,
        "target_rationale": "",
        "required_aspects": [],
        "docs": [],
        "filtered_docs": [],
        "covered_aspects": [],
        "missing_aspects": [],
        "sufficiency_reason": "",
        "grade": "",
        "grade_logs": [],
        "round_pages": [],
        "retry_count": 0,
        "max_retries": 1,
        "rewrite_strategy": "",
        "answer": "",
        "outcome": "",
        "abstain_metadata": None,
        "visited_nodes": [],
    }
    unknown = set(overrides) - set(state)
    if unknown:
        raise KeyError(f"CRAGBaseState에 없는 필드입니다: {sorted(unknown)}")
    state.update(overrides)
    return state


# ---------------------------------------------------------------------------
# 4. 체인 5종(대상 판별 · 문단 판정 · 집합 충분성 · 질의 재작성 · 근거 기반 생성)
# ---------------------------------------------------------------------------

_U05_PROMPTS: dict[str, str] = {
    "target": (
        "질문에서 대상 등급(P100/B200/ANY), 명시 판본(v1.0/v2.0/NONE), 절대 주문 시점(YYYY-MM-DD/YYYY-MM/YYYY/None), "
        "그리고 답해야 할 모든 필수 하위 항목(required_aspects)을 추출하세요. "
        "질문에 '새벽배송'(예: '새벽배송 온 한우 밀키트'), '프레시패스', 'P형', 'P100' 표현이 조금이라도 들어 있으면 절대 ANY로 두지 말고 무조건 target_model='P100'으로 설정하고, 'B형', '베이직', '일반택배', 'B200'이면 'B200'으로 분류하세요. "
        "구약관/구판/v1.0 명시 시 explicit_version='v1.0', 개정약관/개정판/최신/현행/v2.0 명시 시 'v2.0', 그 외 'NONE'. "
        "'반나절', '8시간', '1년 이내' 같은 상대 기간은 purchase_date=None으로 두세요. "
        "required_aspects에는 사용자가 답을 요구하는 질문 항목만 넣으세요(등급명·상황 배경은 쪼개지 마세요). "
        "예: 현관 반나절 방치 해동 공짜 반품 질문 -> ['상온 방치 해동 시 무상 반품 가능 여부'], "
        "보냉백+품질보증 질문 -> ['다회용 알루미늄 보냉백 자동 회수 지원 여부', '일반 생활용품 무상 품질보증 기간']."
    ),
    "grader": (
        "당신은 프레시마켓 이용가이드 RAG의 1차 문단 관련성 검증관입니다.\n"
        "주어진 단일 문단이 [필수 하위 항목] 중 하나 이상에 직접 답할 수 있는 근거를 담고 있는지 판정하세요.\n"
        "- 등급·판본·시행연도 적격성은 이미 코드 필터로 검증되었으므로(예: 2025년 구약관 v1.0은 2026-08-31 주문분까지 유효하며 AMBIGUOUS 질문에서도 필수 근거임), 문단 속 약관 연도 때문에 탈락시키지 말고 [필수 하위 항목] 주제에 대한 정책 내용이 있는지만 보세요.\n"
        "- 복합 질문의 일부 하위 항목만 답하더라도, 그 항목에 대한 명확한 사실 근거가 있으면 answers_question=True로 채택하고 covered_aspects에 해당 항목을 적으세요.\n"
        "- 동의어나 하위 사례(예: 현관 반나절/8시간 방치 -> 6시간 이상 상온 방치 해동, '무상 반품 대상에서 제외·유상 회수비'/'미지원' 명시 -> 가능 여부에 대한 명확한 직접 근거)도 반드시 answers_question=True로 인정합니다.\n"
        "- 문단에 질문한 기능·가격·정책(예: 스마트 냉장고 자동 재주문 앱 구독료, 해외 항공 직구 통관 수수료)이 전혀 언급되지 않았거나 무관한 내용만 있으면 반드시 answers_question=False로 판정하세요."
    ),
    "sufficiency": (
        "[필수 하위 항목] 각각을 [누적 근거 문단 집합] 전체와 하나씩 대조해 근거가 확인된 항목은 covered_aspects에, "
        "근거가 전혀 없는 항목만 missing_aspects에 넣고, 충족된 항목마다 정책 이름과 수치가 붙어 있는 원문 구절 전체를 글자 그대로(요약·생략 금지) aspect_quotes에 채운 뒤 is_sufficient를 결정하세요.\n"
        "- covered_aspects, missing_aspects, aspect_quotes.aspect에는 [필수 하위 항목]의 항목명을 그대로 적으세요.\n"
        "- 서로 다른 정책 항목을 절대 혼동하지 마세요(예: '무상 품질보증 기간 1년/6개월' 문구는 파손·변질 보증 조항일 뿐 '단순 변심 반품 기한 7일/14일'의 근거가 될 수 없으므로 반품 기한은 반드시 missing_aspects로 분류!).\n"
        "- 동의어(현관 반나절/8시간 방치 -> 6시간 이상 상온 방치 해동), 조건부 예외 조항('6시간 이상 상온 방치로 해동된 경우 유상 회수비가 부과되며 무상 반품 대상에서 제외' -> 상온 방치 해동 반품 여부에 대한 충분한 직접 근거), 부정 근거('미지원')도 충분한 근거로 인정해 covered_aspects에 넣고 missing_aspects에서는 빼세요.\n"
        "- missing_aspects가 빈 리스트([])이면 반드시 is_sufficient=True를 반환하세요."
    ),
    "rewriter": (
        "1차 검색에서 충분한 근거를 확보하지 못했습니다. 재작성된 검색어(rewritten_query) 문자열 안에 반드시 원래 등급 코드('{target_model}')와 판본 표기('{target_version}')를 글자 그대로 포함하고(ANY/AMBIGUOUS 제외), "
        "[아직 부족한 하위 항목]을 이용가이드 공식 용어(상온 방치 해동, 무상 반품 제외, 유상 회수비, 반품 기한, 무상 품질보증 등)로 찾는 검색어를 작성하세요. "
        "원 질문이 해동·반품을 물을 때만 구어체(현관 반나절 방치, 공짜 반품)를 해당 공식 용어로 바꾸세요. "
        "원 질문과 부족 항목에 없는 주제·조건을 추가하지 마세요. strategy는 이번 질문에서 실제로 바꾼 내용을 설명하세요. "
        "예를 들어 앱 지원 버전·구독 요금 질문은 그 항목을 유지하고 해동·반품 예시를 적용하지 마세요."
    ),
    "generate": (
        "아래 [채택 근거]에 적힌 사실만 사용해 [필수 하위 항목] 모두에 빠짐없이 정확하게 답하세요. "
        "원문 문단의 핵심 판정 어구(예: '해동', '무상 반품 대상에서 제외', '초기 불량', '14일', '7일', '보냉백', '1년', '미지원')가 해당될 때는 유의어로 바꾸지 말고 원문 어구 그대로 포함해 답하세요. "
        "출처를 표기할 때는 맨 끝에 한 개만 뭉뚱그려 적지 말고, 각 하위 항목(주장·문단) 바로 뒤에 그 주장을 직접 뒷받침한 문단의 출처를 [채택 근거] 헤더의 실제 파일명·등급·판본·쪽수 그대로 각각 연결해 표기하세요"
        "(예: 보냉백 회수 주장 뒤에 `[freshmarket_p100_guide_v2.pdf | 모델=P100 | 판본=v2.0 | 1쪽]`, 품질보증 1년 주장 뒤에 `[freshmarket_p100_guide_v2.pdf | 모델=P100 | 판본=v2.0 | 2쪽]`; 근거 순번을 쪽수로 오기하거나 자리표시자를 적지 마세요!). "
        "적용 판본이 AMBIGUOUS이면 두 판본의 근거를 각각 인용하고 정확한 주문일을 물으세요. 수령일이 없으면 반품 마감 날짜를 계산하지 마세요."
    ),
}

_EVAL_V2_PROMPTS: dict[str, str] = {
    "target": (
        "사용자 질문에서 대상 배송 등급(P100/B200/ANY), 명시 약관 판본(v1.0/v2.0/NONE), 절대 주문 날짜(YYYY-MM-DD/YYYY-MM/YYYY/None), "
        "필수 하위 질문(required_aspects)을 추출하세요. 상대 기간('1년 이내', '8시간')은 purchase_date=None으로 두세요."
    ),
    "grader": (
        "단일 문단이 [필수 하위 항목] 중 하나 이상에 직접 답할 근거(예외 단서·부정 근거 포함)를 담으면 answers_question=True, "
        "질문한 기능·요금·절차가 전혀 없으면 False로 판정하세요."
    ),
    "sufficiency": (
        "[필수 하위 항목] 각각을 [누적 근거 문단 집합]과 대조해 covered_aspects/missing_aspects로 분류하고 충족 항목은 aspect_quotes에 원문 인용구를 적으세요. "
        "품질보증 기간 문구를 단순 변심 반품 기한 근거로 전용하지 마세요. "
        "단, 무상 교환·환불 여부에 대해 예외 조건(예: 상온 방치 해동)을 묻는 질문은 본문 원칙 문단과 다음 쪽 예외 단서 문단이 함께 확인되어야 충분합니다. "
        "missing_aspects가 비어 있을 때만 is_sufficient=True입니다."
    ),
    "rewriter": (
        "대상 등급({target_model})과 판본({target_version})을 보존한 채 [부족한 하위 항목] 중심의 공식 이용가이드 용어로 재검색 쿼리를 작성하세요."
    ),
    "generate": (
        "당신은 프레시마켓 고객행복센터 AI입니다. [채택된 근거 문단]에 적힌 사실만 사용해 [필수 하위 항목] 모두에 정확히 답하고, "
        "사용한 모든 근거 문단의 출처를 답변 끝에 실제 파일명·모델·판본·쪽수 4요소 대괄호 파이프 형식으로 빠짐없이 표기하세요('파일명.pdf' 자리표시자 출력 금지). "
        "(예: [freshmarket_p100_guide_v2.pdf | P100 | v2.0 | 1쪽] [freshmarket_p100_guide_v2.pdf | P100 | v2.0 | 2쪽])"
    ),
}

_HUMAN_TEMPLATES: dict[str, str] = {
    "target": "{question}",
    "grader": "질문: {question}\n필수 하위 항목: {required_aspects}\n요구 등급/판본: {target_model}/{target_version}\n\n문단:\n{doc_text}",
    "sufficiency": "질문: {question}\n필수 하위 항목: {required_aspects}\n\n[누적 근거 문단 집합]\n{evidence_text}",
    "rewriter": "원래 질문: {question}\n보존할 등급: {target_model}\n보존할 판본: {target_version}\n아직 부족한 하위 항목: {missing_aspects}\n이전 검색어: {search_query}",
    "generate": "질문: {question}\n필수 하위 항목: {required_aspects}\n적용 대상: {target_model} ({target_version})\n\n[채택 근거]\n{context}",
}


@dataclass
class CRAGChains:
    """CRAG 노드가 쓰는 체인 5종 묶음. 테스트에서는 ``RunnableLambda`` 가짜 체인으로 바꿔 끼울 수 있습니다."""

    target: Any  # .invoke({"question"}) -> QueryTarget
    grader: Any  # .invoke({...doc_text}) -> GradeDocument
    sufficiency: Any  # .invoke({...evidence_text}) -> EvidenceSufficiency
    rewriter: Any  # .invoke({...missing_aspects}) -> RewrittenQuery
    generate: Any  # .invoke({...context}) -> AIMessage (.content)


def _default_llm():
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0)


def make_chains(llm: Any = None, *, variant: str = "u05_12") -> CRAGChains:
    """구조화 출력(``with_structured_output``) 체인 5종을 만들어 ``CRAGChains``로 돌려줍니다.

    Args:
        llm: LangChain 채팅 모델(생략 시 ``ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0)``)
        variant: ``"eval_v2"``면 06-07 평가용 프롬프트, 그 외(u05_10/11/12)는 05-12 완성형 프롬프트

    Example:
        >>> chains = make_chains(llm)
        >>> parsed = chains.target.invoke({"question": "2026년 10월에 주문한 프레시패스 P100 ..."})
    """
    from langchain_core.prompts import ChatPromptTemplate

    if variant not in CRAG_VARIANTS:
        raise ValueError(f"variant는 {CRAG_VARIANTS} 중 하나여야 합니다: {variant!r}")
    model = llm if llm is not None else _default_llm()
    prompts = _EVAL_V2_PROMPTS if variant == "eval_v2" else _U05_PROMPTS

    def _prompt(key: str) -> Any:
        return ChatPromptTemplate.from_messages([("system", prompts[key]), ("human", _HUMAN_TEMPLATES[key])])

    return CRAGChains(
        target=_prompt("target") | model.with_structured_output(QueryTarget),
        grader=_prompt("grader") | model.with_structured_output(GradeDocument),
        sufficiency=_prompt("sufficiency") | model.with_structured_output(EvidenceSufficiency),
        rewriter=_prompt("rewriter") | model.with_structured_output(RewrittenQuery),
        generate=_prompt("generate") | model,
    )


# ---------------------------------------------------------------------------
# 5. 그래프 조립
# ---------------------------------------------------------------------------


def _format_docs(docs: List[Document]) -> str:
    from langchain_lecture.rag_baseline import format_docs_with_citations

    return format_docs_with_citations(docs)


def _sorted_pages(docs: List[Document]) -> List[Any]:
    pages = {d.metadata.get("page_num") for d in docs if d.metadata.get("page_num") is not None}
    return sorted(pages, key=lambda p: (not isinstance(p, int), p if isinstance(p, int) else str(p)))


def _content(msg: Any) -> str:
    return str(getattr(msg, "content", msg)).strip()


def build_crag_graph(
    vectorstore: Any,
    llm: Any = None,
    *,
    variant: str = "u05_12",
    chains: CRAGChains | None = None,
    checkpointer: Any = None,
    guard_target: bool = True,
):
    """변형(variant)에 맞는 CRAG ``StateGraph``를 조립해 컴파일된 그래프를 돌려줍니다.

    Args:
        vectorstore: ``similarity_search(query, k, filter=None)``와 ``get(where=..., include=[])``를 지원하는 벡터 DB
            (예: ``get_manual_vectorstore(persist_name="chroma_u05_12")``)
        llm: 채팅 모델(생략 시 gpt-6-luna). ``chains``를 직접 주면 무시됩니다.
        variant: ``"u05_10"`` · ``"u05_11"`` · ``"u05_12"``(기본) · ``"eval_v2"``
        chains: 미리 만든 ``CRAGChains``(가짜 체인으로 오프라인 테스트할 때)
        checkpointer: 선택. ``InMemorySaver()`` 등을 넘기면 thread_id별로 상태가 저장됩니다.
        guard_target: 기본 True. 원문과 추출 결과를 교차 대조해 임의 월·판본 보간으로 한쪽 약관을 단정하지 못하게 막습니다.

    Example:
        >>> crag_app = build_crag_graph(vectorstore, llm)              # 05-12 6노드 완성형
        >>> res = run_crag(crag_app, "새벽배송 온 한우 밀키트 현관에 반나절 뒀다가 녹았는데 공짜 반품 되나요?")
        >>> res["visited_nodes"]
        ['analyze_target', 'retrieve', 'grade_docs', 'rewrite_query', 'retrieve', 'grade_docs', 'generate']
    """
    from langgraph.graph import END, START, StateGraph

    if variant not in CRAG_VARIANTS:
        raise ValueError(f"variant는 {CRAG_VARIANTS} 중 하나여야 합니다: {variant!r}")
    ch = chains if chains is not None else make_chains(llm, variant=variant)
    vs = vectorstore

    # ---- 공통 노드 ① 대상 판별 -------------------------------------------------
    def _analyze(question: str) -> Dict[str, Any]:
        parsed: QueryTarget = ch.target.invoke({"question": question})
        exp_v, p_date = (
            guard_extracted_target(question, parsed.explicit_version, parsed.purchase_date)
            if guard_target
            else (parsed.explicit_version, parsed.purchase_date)
        )
        version, rule = resolve_target_version(exp_v, p_date)
        return {
            "target_model": parsed.target_model,
            "target_version": version,
            "purchase_date": p_date,
            "target_rationale": f"{rule} | {parsed.rationale}",
            "required_aspects": parsed.required_aspects or [question],
        }

    def analyze_target(state: CRAGBaseState) -> Dict[str, Any]:
        """질문 → 등급·판본·필수 하위 질문 판별(판본 날짜 비교는 Python이 결정)."""
        return {**_analyze(state["question"]), "search_query": state["question"], "visited_nodes": ["analyze_target"]}

    # ---- 공통 노드 ② 검색 ------------------------------------------------------
    def retrieve(state: CRAGBaseState) -> Dict[str, Any]:
        """1차(retry_count=0)는 필터 없이 k=2, 재검색부터는 등급·판본 메타데이터 필터로 넓게 찾습니다."""
        query = state.get("search_query") or state["question"]
        tm, tv = state.get("target_model", ""), state.get("target_version", "")
        extra: Dict[str, Any] = {}
        if variant == "eval_v2" and (not tm or not tv or not state.get("required_aspects")):
            # 평가용 개정판 v2: analyze_target 노드 없이 retrieve 첫 호출에서 대상 판별을 함께 수행합니다.
            extra = _analyze(state["question"])
            tm, tv = extra["target_model"], extra["target_version"]

        if variant == "u05_10" or state.get("retry_count", 0) == 0:
            docs = vs.similarity_search(query, k=2)
        elif variant == "u05_11":
            flt = build_chroma_filter(tm, tv) if tm in ("P100", "B200") else None
            docs = vs.similarity_search(query, k=5, filter=flt) if flt else vs.similarity_search(query, k=5)
        elif variant == "u05_12":
            if tm in ("P100", "B200") and tv in ("v1.0", "v2.0"):
                docs = vs.similarity_search(query, k=5, filter=build_chroma_filter(tm, tv))
            elif tm in ("P100", "B200"):
                # AMBIGUOUS: v1.0 4건 + v2.0 4건을 따로 찾아 양쪽 판본 근거를 모두 확보합니다.
                docs = vs.similarity_search(query, k=4, filter=build_chroma_filter(tm, "v1.0")) + vs.similarity_search(
                    query, k=4, filter=build_chroma_filter(tm, "v2.0")
                )
            else:
                docs = vs.similarity_search(query, k=5)
        else:  # eval_v2
            if tm in ("P100", "B200"):
                flt = build_chroma_filter(tm, tv)
                avail = len(vs.get(where=flt, include=[]).get("ids", []))
                docs = vs.similarity_search(query, k=min(4, max(1, avail)), filter=flt) if avail > 0 else []
            else:
                docs = vs.similarity_search(query, k=4)
        return {**extra, "search_query": query, "docs": docs, "visited_nodes": ["retrieve"]}

    # ---- 공통 노드 ③ 근거 판정(문단 1단계 + 집합 2단계) ------------------------
    def grade_docs(state: CRAGBaseState) -> Dict[str, Any]:
        """메타데이터 하드 가드 → LLM 문단 판정 → (누적) 집합 충분성 판정."""
        tm, tv = state["target_model"], state["target_version"]
        required = state.get("required_aspects") or [state["question"]]
        aspects_str = ", ".join(required)
        round_num = state.get("retry_count", 0) + 1
        round_passed: List[Document] = []
        logs: List[Dict[str, Any]] = []

        for doc in state["docs"]:
            m = doc.metadata
            dm, dv = m.get("product_model", "UNKNOWN"), m.get("version", "UNKNOWN")
            covered: List[str] = []
            if tv == "INVALID_DATE":
                passed, reason = False, f"유효하지 않은 주문 시점({state.get('purchase_date')}) -> 주문일 재확인 필요"
            elif tm != "ANY" and dm != tm:
                passed, reason = False, f"등급 불일치 (요구={tm}, 문단={dm})"
            elif tv != "AMBIGUOUS" and dv != tv:
                passed, reason = False, f"판본 불일치 (요구={tv}, 문단={dv})"
            else:
                verdict: GradeDocument = ch.grader.invoke(
                    {"question": state["question"], "required_aspects": aspects_str, "target_model": tm, "target_version": tv, "doc_text": doc.page_content}
                )
                passed, reason, covered = bool(verdict.answers_question), verdict.reason, list(verdict.covered_aspects)
            logs.append(
                {
                    "attempt": round_num,
                    "source_file": m.get("source_file"),
                    "product_model": dm,
                    "version": dv,
                    "page_num": m.get("page_num"),
                    "passed": passed,
                    "covered_aspects": covered,
                    "reason": reason,
                }
            )
            if passed:
                round_passed.append(doc)

        # 리듀서가 저장할 결과와 똑같이, 판정용 누적 집합을 미리 계산합니다(state는 노드 안에서 바뀌지 않음).
        merged = merge_unique_docs(state.get("filtered_docs", []), round_passed)
        merged_text = re.sub(r"\s+", " ", " ".join(d.page_content for d in merged)).strip()
        if tv == "INVALID_DATE":
            grade, covered_all, missing, reason = "insufficient", [], ["정확한 주문일(연·월·일) 재확인"], "유효하지 않은 주문 시점으로 판본 확정 거부"
        elif not merged:
            grade, covered_all, missing, reason = "insufficient", [], list(required), "채택된 근거 문단이 0건입니다."
        elif variant == "u05_12" and tv == "AMBIGUOUS":
            versions = {d.metadata.get("version") for d in merged}
            if _asks_return_period(state["question"]) or any(_asks_return_period(r) for r in required):
                versions = set(_return_period_sources(merged))
            if not {"v1.0", "v2.0"}.issubset(versions):
                missing = [f"{v} 직접 근거" for v in ("v1.0", "v2.0") if v not in versions]
                grade, covered_all, reason = "insufficient", [], f"주문일 경계 양쪽의 근거 필요: {missing}"
            elif len(required) == 1:
                ok_pol, msg_pol = _policy_evidence_ok(required[0], merged_text)
                if ok_pol:
                    grade, covered_all, missing, reason = "sufficient", list(required), [], "v1.0 및 v2.0 양쪽 판본 근거 확보"
                else:
                    grade, covered_all, missing, reason = "insufficient", [], list(required), msg_pol
            else:
                suff = ch.sufficiency.invoke(
                    {"question": state["question"], "required_aspects": aspects_str, "evidence_text": _format_docs(merged)}
                )
                covered_all, missing, ok_suff, reason = verify_aspect_sufficiency(required, suff, merged)
                grade = "sufficient" if (ok_suff and not missing) else "insufficient"
        elif variant == "u05_12" and len(required) == 1:
            ok_pol, msg_pol = _policy_evidence_ok(required[0], merged_text)
            if ok_pol:
                grade, covered_all, missing, reason = "sufficient", list(required), [], f"단일 필수 항목({required[0]}) 근거 {len(merged)}건 확보"
            else:
                grade, covered_all, missing, reason = "insufficient", [], list(required), msg_pol
        else:
            suff = ch.sufficiency.invoke(
                {"question": state["question"], "required_aspects": aspects_str, "evidence_text": _format_docs(merged)}
            )
            covered_all, missing, ok_suff, reason = verify_aspect_sufficiency(required, suff, merged)
            grade = "sufficient" if (ok_suff and not missing) else "insufficient"

        return {
            "filtered_docs": round_passed,  # 리듀서(merge_unique_docs)가 기존 채택 문단과 병합
            "covered_aspects": covered_all,
            "missing_aspects": missing,
            "sufficiency_reason": reason,
            "grade": grade,
            "grade_logs": logs,
            "round_pages": [
                {
                    "round": round_num,
                    "this_round_passed_pages": _sorted_pages(round_passed),
                    "merged_total_pages": _sorted_pages(merged),
                    "merged_doc_count": len(merged),
                }
            ],
            "visited_nodes": ["grade_docs"],
        }

    # ---- 노드 ④ 질의 재작성 ----------------------------------------------------
    def rewrite_query(state: CRAGBaseState) -> Dict[str, Any]:
        """아직 부족한 하위 항목(missing_aspects)만 공식 용어로 바꾼 재검색어를 만듭니다(등급·판본 보존)."""
        missing = state.get("missing_aspects") or state.get("required_aspects") or [state["question"]]
        rw: RewrittenQuery = ch.rewriter.invoke(
            {
                "question": state["question"],
                "target_model": state["target_model"],
                "target_version": state["target_version"],
                "missing_aspects": ", ".join(missing),
                "search_query": state["search_query"],
            }
        )
        return {
            "search_query": rw.rewritten_query,
            "rewrite_strategy": rw.strategy,
            "retry_count": state.get("retry_count", 0) + 1,
            "visited_nodes": ["rewrite_query"],
        }

    # ---- 노드 ⑤ 근거 기반 생성 -------------------------------------------------
    def generate(state: CRAGBaseState) -> Dict[str, Any]:
        """채택 문단만 문맥으로 답변을 생성합니다(u05_12는 검증된 출처 목록을 결정론적으로 덧붙임)."""
        tv = state["target_version"]
        required = state.get("required_aspects") or [state["question"]]
        if variant == "u05_12" and tv == "AMBIGUOUS" and len(required) == 1 and _asks_return_period(required[0]):
            sources = _return_period_sources(state["filtered_docs"])
            lines = []
            for version, period in [("v1.0", "전"), ("v2.0", "당일 및 이후")]:
                days, doc = sources[version]
                m = doc.metadata
                tag = f"[{m['source_file']} | 모델={m['product_model']} | 판본={version} | {m['page_num']}쪽]"
                lines.append(f"2026년 9월 1일 {period} 주문은 상품 수령일로부터 {days}일 이내입니다. {tag}")
            body = "\n".join(lines + ["정확한 주문일(월·일)을 알려 주세요."])
        else:
            body = _content(
                ch.generate.invoke(
                    {
                        "question": state["question"],
                        "required_aspects": ", ".join(state.get("required_aspects") or [state["question"]]),
                        "target_model": state["target_model"],
                        "target_version": tv,
                        "context": _format_docs(state["filtered_docs"]),
                    }
                )
            )
        answer = body
        if variant == "u05_12":
            seen, tags = set(), []
            for d in sorted(state["filtered_docs"], key=lambda x: (x.metadata.get("source_file", ""), x.metadata.get("page_num", 0))):
                m = d.metadata
                key = (m.get("source_file"), m.get("product_model"), m.get("version"), m.get("page_num"))
                if key not in seen:
                    seen.add(key)
                    tags.append(f"[{key[0]} | 모델={key[1]} | 판본={key[2]} | {key[3]}쪽]")
            answer = f"{body}\n\n검증된 출처: " + ", ".join(tags)
        return {"answer": answer, "outcome": "generated", "visited_nodes": ["generate"]}

    # ---- 노드 ⑥ 안전 보류 ------------------------------------------------------
    def abstain_response(state: CRAGBaseState) -> Dict[str, Any]:
        """재검색 상한까지 근거가 부족하면 LLM 호출 없이 결정론적 보류 답변을 돌려줍니다."""
        missing = list(state.get("missing_aspects") or [])
        if variant == "eval_v2":
            # 답변 본문은 표준 보류 1문장만, 미확보 항목·재검색 정보는 abstain_metadata로 분리(06-05 자동 채점 호환)
            meta = {
                "target_model": state.get("target_model", ""),
                "target_version": state.get("target_version", ""),
                "missing_aspects": missing,
                "retry_count": state.get("retry_count", 0),
                "search_query": state.get("search_query", ""),
            }
            return {"answer": STANDARD_ABSTAIN_MESSAGE, "outcome": "abstained", "abstain_metadata": meta, "visited_nodes": ["abstain_response"]}
        missing_line = f" / 미확보 항목: {missing}" if missing else ""
        date_hint = (
            " 정확한 주문일(연·월·일)을 알려 주시면 적용 약관을 확인해 안내해 드리겠습니다."
            if state.get("target_version") in ("AMBIGUOUS", "INVALID_DATE")
            else ""
        )
        msg = (
            f"제공된 문서({state['target_model']} · {state['target_version']} 기준)에서 "
            f"해당 질문에 대한 충분한 직접 근거를 확인할 수 없어 답변을 보류합니다. "
            f"(재검색 {state['retry_count']}회 수행 / 재작성 검색어: '{state['search_query']}'{missing_line}){date_hint}"
        )
        return {"answer": msg, "outcome": "abstained", "visited_nodes": ["abstain_response"]}

    # ---- 라우터 ---------------------------------------------------------------
    def route_after_grade(state: CRAGBaseState) -> str:
        """충분 → generate / 재시도 여유 → rewrite_query / 상한 소진(또는 무효 날짜) → abstain_response(또는 종료)."""
        if state["grade"] == "sufficient":
            return "generate"
        if state.get("target_version") == "INVALID_DATE":
            return "end_no_evidence" if variant == "u05_11" else "abstain_response"
        if state.get("retry_count", 0) < state.get("max_retries", 1):
            return "rewrite_query"
        return "end_no_evidence" if variant == "u05_11" else "abstain_response"

    g = StateGraph(CRAGBaseState)
    if variant != "eval_v2":
        g.add_node("analyze_target", analyze_target)
    g.add_node("retrieve", retrieve)
    g.add_node("grade_docs", grade_docs)

    if variant == "eval_v2":
        g.add_edge(START, "retrieve")
    else:
        g.add_edge(START, "analyze_target")
        g.add_edge("analyze_target", "retrieve")
    g.add_edge("retrieve", "grade_docs")

    if variant == "u05_10":
        g.add_edge("grade_docs", END)
    else:
        g.add_node("rewrite_query", rewrite_query)
        g.add_node("generate", generate)
        if variant == "u05_11":
            g.add_conditional_edges(
                "grade_docs", route_after_grade, {"generate": "generate", "rewrite_query": "rewrite_query", "end_no_evidence": END}
            )
        else:
            g.add_node("abstain_response", abstain_response)
            g.add_conditional_edges(
                "grade_docs",
                route_after_grade,
                {"generate": "generate", "rewrite_query": "rewrite_query", "abstain_response": "abstain_response"},
            )
            g.add_edge("abstain_response", END)
        g.add_edge("rewrite_query", "retrieve")
        g.add_edge("generate", END)

    return g.compile(checkpointer=checkpointer) if checkpointer is not None else g.compile()


def run_crag(graph: Any, question: str, max_retries: int = 1, *, config: Optional[Dict[str, Any]] = None, **state_overrides: Any) -> Dict[str, Any]:
    """CRAG 그래프 실행 표준 진입점: 초기 상태를 채우고 ``recursion_limit=12``로 실행해 최종 상태를 돌려줍니다.

    Example:
        >>> res = run_crag(crag_app, "프레시마켓 전용 스마트 냉장고 자동 재주문 앱의 월 구독료는?")
        >>> res["outcome"]
        'abstained'
    """
    cfg = {"recursion_limit": 12, **(config or {})}
    return graph.invoke(make_init_state(question, max_retries=max_retries, **state_overrides), config=cfg)
