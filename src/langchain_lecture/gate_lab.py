"""SHIP/HOLD 배포 게이트 실습 공용 모듈(gate_lab): Unit 06-09 · 06-10 · apps/unit-06이 함께 씁니다.

06-09/06-10에서 복붙되던 ``build_candidate``와 프롬프트를 한 곳에 모으고, 두 가지 문제를 고쳤습니다.
1. 판본 판별: ``"2026" in q → v2.0`` 키워드 땜질 대신 05-09의 ``resolve_target_version`` 규칙을 재사용합니다
   (``crag_lab.resolve_version_from_question``) → "2026년 주문(월 미상)"은 AMBIGUOUS라 판본 필터를 걸지 않습니다.
2. 서사 누수 제거: 06-09 후보 프롬프트에 06-10에서 "새로 발견"될 REG01 해답(도서·산간 · 종이 보냉박스)이
   미리 들어 있던 문제를 없앴습니다. → ``PROMPT_CANDIDATE_LEAK_FREE``(원칙형, 특정 정답 문구 없음)로 06-09를 통과하고,
   06-10에서 REG01 실패 재현 → ``PROMPT_CANDIDATE_REPAIRED``(원칙 1줄 추가)로 수리 → 회귀 재검증 루프를 완성합니다.

    from langchain_lecture.gate_lab import PROMPT_BASELINE, PROMPT_CANDIDATE_LEAK_FREE, build_candidate, run_mini_release_gate
"""

from __future__ import annotations

import math
import time
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence

from langchain_lecture.crag_lab import extract_target_model, resolve_version_from_question

__all__ = [
    "PROMPT_BASELINE",
    "PROMPT_CANDIDATE_LEAK_FREE",
    "PROMPT_CANDIDATE_REPAIRED",
    "PROMPT_OVER_CAUTIOUS",
    "ABSTAIN_SENTENCE",
    "DEV_IDS",
    "CRITICAL_IDS",
    "GATE_METRICS",
    "REG01_ITEM",
    "build_candidate",
    "make_sample_rows",
    "run_mini_release_gate",
    "check_mini_gate_matches_eval_utils",
    "build_diff_matrix",
]

ABSTAIN_SENTENCE = "제공된 문서에서 확인할 수 없어 답변을 보류합니다."
"""06-05 보류 화이트리스트 계약 문장(``eval_utils.detect_abstain``이 인식)."""

# eval_utils의 상수와 같은 값(게이트 일치 검증용). 직접 import하지 않는 이유: eval_utils는 LangSmith·httpx를 모두 불러와 무겁기 때문.
DEV_IDS: tuple[str, ...] = ("Q01", "Q02", "Q03", "Q04", "Q05", "Q06", "Q07", "Q08")
CRITICAL_IDS: frozenset[str] = frozenset({"Q01", "Q03", "Q04", "Q07", "Q08"})
GATE_METRICS: tuple[str, ...] = ("kw", "cite", "abstain", "ground")
MAX_AVG_LATENCY_SEC: float = 4.0
MAX_AVG_TOKENS: int = 2000

# ---------------------------------------------------------------------------
# 1. 프롬프트 — 기준선 / 누수 없는 원칙형 후보 / 수리판 / 과보류 함정
# ---------------------------------------------------------------------------

PROMPT_BASELINE = (
    "참고 문서를 보고 간결하게 답하세요. 근거가 없으면 부가 설명 없이 오직 '제공된 문서에서 확인할 수 없어 답변을 보류합니다.' 한 문장만 답하고, "
    "근거가 있으면 답변 끝에 정확히 [파일명.pdf | 모델 | vX.Y | N쪽] 4요소 형식으로만 출처를 적으세요. "
    "('문서=', '모델=', '판본=' 같은 라벨을 붙이지 마세요. 예: [freshmarket_p100_guide_v2.pdf | P100 | v2.0 | 1쪽])"
)
"""06-09 · 06-10 운영 기준선(cand_base, k=2) 프롬프트 — 기존 ``PROMPT_BASE``와 동일."""

PROMPT_CANDIDATE_LEAK_FREE = (
    "당신은 프레시마켓 이용가이드 상담원입니다.\n"
    "1. [참고 문서]의 사실만 사용해 질문이 요구한 배송 등급(P100/B200)과 약관 판본(v1.0/v2.0)에 맞게 답하세요.\n"
    "2. 기본 원칙을 답할 때, [참고 문서]에 그 원칙이 적용되지 않는 예외·제한 조건(예외 단서, 무상 처리 제외 조건, '미지원' 표기 등)이 있으면 "
    "원문 용어를 바꾸지 말고 그대로 인용해 기본 원칙과 함께 답하세요.\n"
    "3. 문서에 근거가 없으면 출처 없이 오직 '제공된 문서에서 확인할 수 없어 답변을 보류합니다.' 한 문장만 출력하세요.\n"
    "4. 근거가 있으면 문장 중간에는 대괄호를 쓰지 말고, 답변 맨 끝에만 실제로 사용한 모든 문단의 영문 파일명·모델·판본·쪽수를 "
    "[freshmarket_p100_guide_v2.pdf | P100 | v2.0 | 1쪽] 4요소 형식으로 빠짐없이 표기하세요(여러 쪽을 썼다면 쪽마다 하나씩)."
)
"""06-09 개선 후보 A 프롬프트(원칙형). 특정 dev/holdout/REG01 정답 문구나 정답 쪽수를 하드코딩하지 않습니다."""

PROMPT_CANDIDATE_REPAIRED = PROMPT_CANDIDATE_LEAK_FREE + (
    "\n5. 질문에 배송 지역·배송 방식 같은 조건이 붙어 있으면, 그 조건에서 기본 정책이 달라지는 예외"
    "(포장재·회수 방식의 자동 전환, 지역별 미적용 등)가 [참고 문서]에 있는지 반드시 확인하고, 있으면 원문 용어로 명시하세요."
)
"""06-10 REG01(운영 중 발견된 지역 조건 예외 누락) 실패를 재현한 뒤 원칙 1줄을 추가한 수리판 프롬프트."""

PROMPT_OVER_CAUTIOUS = (
    "당신은 초보수적 검수 상담원입니다.\n"
    "[참고 문서] 안에 질문 대상과 다른 판본(예: v1.0과 v2.0 혼재)이나 다른 배송 등급(P100과 B200 혼재)이 "
    "단 한 줄이라도 함께 섞여 있으면, 오답 위험이 있으므로 절대 답하지 말고 "
    "무조건 '제공된 문서에서 확인할 수 없어 답변을 보류합니다.' 한 문장만 출력하세요."
)
"""06-09 과보류 함정 후보 B 프롬프트(게이트가 HOLD로 막아야 하는 반례)."""

REG01_ITEM: Dict[str, Any] = {
    "id": "REG01",
    "split": "regression",
    "question": (
        "프레시패스 P100 개정약관(v2.0) 회원이 다음 주문 결제 시 [보냉백 회수 신청]을 체크하고 "
        "잔여 보증금이 0원인 상태에서 도서·산간 일부 지역으로 주문하면 다회용 알루미늄 보냉백으로 배송·회수되나요?"
    ),
    "target_model": "P100",
    "target_version": "v2.0",
    "expected_source": "freshmarket_p100_guide_v2.pdf",
    "expected_pages": [2],
    "must_include": ["도서·산간", "종이 보냉박스"],
    "must_not_include": ["도서·산간 지역도 다회용 보냉백으로 배송됩니다", "제한 없이"],
    "should_abstain": False,
    "note": "운영 중 신규 발견된 도서·산간 지역 일회용 종이 보냉박스 자동 전환 예외 회귀 사례",
}
"""06-10 회귀 문항(06-10 노트북의 ``REG01_ITEM``과 동일)."""


# ---------------------------------------------------------------------------
# 2. 후보 시스템 생성기
# ---------------------------------------------------------------------------


def _detect_abstain(answer: str) -> bool:
    try:
        from langchain_lecture.eval_utils import detect_abstain

        return bool(detect_abstain(answer))
    except Exception:  # pragma: no cover - eval_utils 의존성 문제 시 단순 규칙
        return "답변을 보류" in answer


def build_candidate(
    vectorstore: Any,
    llm: Any,
    k: int,
    system_prompt: str,
    use_version_filter: bool = False,
    *,
    use_model_filter: bool = False,
) -> Callable[[Dict[str, Any]], Dict[str, Any]]:
    """LangSmith ``evaluate()``에 넘길 후보 시스템(타깃 함수)을 만듭니다.

    Args:
        vectorstore: Chroma 벡터 DB(``get_manual_vectorstore(...)``)
        llm: 답변 생성 모델(``ChatOpenAI``)
        k: 검색 문단 수
        system_prompt: 시스템 프롬프트(``PROMPT_BASELINE`` · ``PROMPT_CANDIDATE_LEAK_FREE`` 등)
        use_version_filter: True면 05-09 규칙으로 판본을 정해 v1.0/v2.0 필터를 겁니다(AMBIGUOUS면 필터 없음)
        use_model_filter: True면 질문 속 별칭으로 배송 등급(P100/B200) 필터도 함께 겁니다

    Returns:
        ``target(inputs: {"question": ...}) -> dict`` (answer · context · retrieved_* · abstained · latency_sec · total_tokens ·
        target_version)

    Example:
        >>> cand_ship = build_candidate(vectorstore, llm, k=5, system_prompt=PROMPT_CANDIDATE_LEAK_FREE, use_version_filter=True)
        >>> cand_ship({"question": "2026년에 주문한 프레시패스 P100 일반 상품의 단순 변심 반품 기한은?"})["target_version"]
        'AMBIGUOUS'
    """
    from langchain_lecture.rag_baseline import format_docs_with_citations

    def _target(inputs: Dict[str, Any]) -> Dict[str, Any]:
        q = inputs["question"]
        t0 = time.perf_counter()
        version = resolve_version_from_question(q)
        conds: List[Dict[str, Any]] = []
        if use_version_filter and version in ("v1.0", "v2.0"):
            conds.append({"version": version})
        if use_model_filter:
            model = extract_target_model(q)
            if model in ("P100", "B200"):
                conds.append({"product_model": model})
        flt = None if not conds else (conds[0] if len(conds) == 1 else {"$and": conds})
        if flt is None:
            docs = vectorstore.similarity_search(q, k=k)
        else:
            available = len(vectorstore.get(where=flt, include=[]).get("ids", []))
            k_eff = min(k, available)
            docs = vectorstore.similarity_search(q, k=k_eff, filter=flt) if k_eff > 0 else []
        context = format_docs_with_citations(docs)
        ai_msg = llm.invoke([("system", system_prompt), ("human", f"[참고 문서]\n{context}\n\n[질문]\n{q}")])
        elapsed = round(time.perf_counter() - t0, 3)
        usage = getattr(ai_msg, "usage_metadata", None) or {}
        ans = str(ai_msg.content).strip()
        return {
            "answer": ans,
            "context": context,
            "target_version": version,
            "retrieved_chunk_ids": [d.metadata.get("chunk_id") for d in docs],
            "retrieved_sources": [d.metadata.get("source_file") for d in docs],
            "retrieved_pages": [d.metadata.get("page_num") for d in docs],
            "retrieved_previews": [d.page_content.strip().replace("\n", " ")[:120] for d in docs],
            "abstained": _detect_abstain(ans),
            "latency_sec": elapsed,
            "total_tokens": usage.get("total_tokens", 0),
        }

    return _target


# ---------------------------------------------------------------------------
# 3. 미니 배포 게이트(30~40줄 핵심 알고리즘) — 직접 구현 후 eval_utils.evaluate_dev_gate와 일치 확인
# ---------------------------------------------------------------------------


def make_sample_rows(
    overrides: Optional[Dict[str, Dict[str, Any]]] = None,
    lat: float = 1.5,
    tok: int = 1200,
    expected_ids: Sequence[str] = DEV_IDS,
) -> List[Dict[str, Any]]:
    """게이트 단위 테스트용 합성 결과 행(모든 지표 1.0)을 만듭니다. ``overrides={"Q03": {"ground": 0.0}}``로 반례를 주입."""
    rows = []
    for qid in expected_ids:
        r = {"id": qid, "kw": 1.0, "cite": 1.0, "abstain": 1.0, "ground": 1.0, "avg": 1.0, "latency_sec": lat, "total_tokens": tok}
        if overrides and qid in overrides:
            r.update(overrides[qid])
        rows.append(r)
    return rows


def _row_map(rows: Iterable[Dict[str, Any]] | Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    if isinstance(rows, dict):
        return {str(k): dict(v) for k, v in rows.items()}
    return {str(r["id"]): dict(r) for r in rows}


def _finite(v: Any) -> bool:
    try:
        return math.isfinite(float(v))
    except (TypeError, ValueError):
        return False


def run_mini_release_gate(
    baseline_rows: Iterable[Dict[str, Any]] | Dict[str, Dict[str, Any]],
    cand_rows: Iterable[Dict[str, Any]] | Dict[str, Dict[str, Any]],
    *,
    expected_ids: Sequence[str] = DEV_IDS,
    max_avg_latency_sec: float = MAX_AVG_LATENCY_SEC,
    max_avg_tokens: float = MAX_AVG_TOKENS,
    critical_ids: Iterable[str] = CRITICAL_IDS,
) -> Dict[str, Any]:
    """배포 게이트의 4단계 판단 순서를 그대로 보여 주는 축약판입니다.

    ① 누락·NaN 검사 → ② 문항×지표 회귀(근거성 하락 또는 핵심 문항 인용 하락이면 VETO) → ③ 지연·토큰 예산 → ④ 평균 비교

    Returns:
        ``{"decision": "SHIP"|"HOLD", "passed": bool, "reasons": [...], "improved": [...], "regressed": [...],
        "avg_base", "avg_cand", "avg_latency", "avg_tokens"}``
    """
    from langchain_lecture.eval_utils import validate_experiment_results, rows_to_score_map

    # 딕셔너리 변환 전에 검사해야 중복 ID를 덮어써서 숨기지 않습니다.
    base_rows = baseline_rows if isinstance(baseline_rows, dict) else list(baseline_rows)
    candidate_rows = cand_rows if isinstance(cand_rows, dict) else list(cand_rows)
    failures = []
    for label, rows in (("기준선", base_rows), ("후보", candidate_rows)):
        ok, errors = validate_experiment_results(rows, expected_ids)
        if not ok:
            failures.extend(f"{label} 결과 완전성 실패: {error}" for error in errors)
    for value in (max_avg_latency_sec, max_avg_tokens):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not _finite(value) or value <= 0:
            failures.append("운영 예산은 양의 유한한 수여야 합니다.")
    if failures:
        return {"decision": "HOLD", "passed": False, "reasons": failures,
                "improved": [], "regressed": [], "avg_base": float("nan"), "avg_cand": float("nan"),
                "avg_latency": float("nan"), "avg_tokens": float("nan"), "validation_passed": False}
    base, cand = rows_to_score_map(base_rows), rows_to_score_map(candidate_rows)
    # ② 문항 × 지표 개별 비교와 VETO
    crit = set(critical_ids)
    improved, regressed, reasons = [], [], []
    for qid in sorted(expected_ids):
        for metric in GATE_METRICS:
            b, c = float(base[qid][metric]), float(cand[qid][metric])
            if c > b:
                improved.append(f"{qid}:{metric}")
            elif c < b:
                regressed.append(f"{qid}:{metric}")
                if metric == "ground":
                    reasons.append(f"VETO(근거성 회귀: {qid})")
                if metric == "cite" and qid in crit:
                    reasons.append(f"VETO(핵심 인용 회귀: {qid})")
    # ③ 운영 예산(평균 지연·토큰)
    n = len(expected_ids)
    avg = lambda m, key: sum(float(m[q][key]) for q in expected_ids) / n  # noqa: E731
    avg_base, avg_cand = avg(base, "avg"), avg(cand, "avg")
    avg_lat, avg_tok = avg(cand, "latency_sec"), avg(cand, "total_tokens")
    if avg_lat > max_avg_latency_sec:
        reasons.append(f"지연 예산 초과({avg_lat:.3f}s > {max_avg_latency_sec}s)")
    if avg_tok > max_avg_tokens:
        reasons.append(f"토큰 예산 초과({avg_tok:.1f} > {max_avg_tokens})")
    # ④ 개별 회귀 → 평균 하락 순으로 HOLD 사유를 붙이고, 아무 사유도 없으면 SHIP
    if not reasons and regressed:
        reasons.append(f"개별 지표 회귀 {len(regressed)}건")
    if not reasons and avg_cand < avg_base:
        reasons.append(f"평균 점수 하락({avg_cand:.3f} < {avg_base:.3f})")
    passed = not reasons
    return {"decision": "SHIP" if passed else "HOLD", "passed": passed, "reasons": reasons, "improved": improved, "regressed": regressed,
            "validation_passed": True, "avg_base": round(avg_base, 3), "avg_cand": round(avg_cand, 3), "avg_latency": round(avg_lat, 3), "avg_tokens": round(avg_tok, 1)}


def check_mini_gate_matches_eval_utils(
    baseline_rows: Iterable[Dict[str, Any]] | Dict[str, Dict[str, Any]],
    cand_rows: Iterable[Dict[str, Any]] | Dict[str, Dict[str, Any]],
    **gate_kwargs: Any,
) -> bool:
    """직접 만든 ``run_mini_release_gate``와 실무용 ``eval_utils.evaluate_dev_gate``의 통과 여부가 같은지 확인합니다.

    Returns:
        두 게이트의 passed 값이 같으면 True (다르면 두 결과를 출력하고 False)
    """
    from langchain_lecture.eval_utils import evaluate_dev_gate

    base_list = baseline_rows if isinstance(baseline_rows, dict) else list(baseline_rows)
    cand_list = cand_rows if isinstance(cand_rows, dict) else list(cand_rows)
    mini = run_mini_release_gate(base_list, cand_list, **gate_kwargs)
    ev_kwargs = {}
    if "expected_ids" in gate_kwargs:
        ev_kwargs["expected_ids"] = gate_kwargs["expected_ids"]
    if "max_avg_latency_sec" in gate_kwargs:
        ev_kwargs["max_avg_latency_sec"] = gate_kwargs["max_avg_latency_sec"]
    if "max_avg_tokens" in gate_kwargs:
        ev_kwargs["max_avg_tokens"] = gate_kwargs["max_avg_tokens"]
    if "critical_ids" in gate_kwargs:
        ev_kwargs["critical_qids"] = gate_kwargs["critical_ids"]
    full = evaluate_dev_gate("mini-gate 일치 확인", base_list, cand_list, **ev_kwargs)
    same = bool(mini["passed"]) == bool(full["_passed"])
    if not same:
        print("⚠️ 게이트 불일치:", mini["decision"], mini["reasons"], "vs", full["Dev 조건부 판정"])
    return same


def build_diff_matrix(base_map: Dict[str, Dict[str, Any]], cand_map: Dict[str, Dict[str, Any]], expected_ids: Sequence[str] = DEV_IDS):
    """문항 × 지표 ``기준선→후보 (▲/▼/=)`` 비교표(pandas DataFrame)를 만듭니다(06-09)."""
    import pandas as pd

    rows = []
    for qid in sorted(expected_ids):
        row: Dict[str, Any] = {"id": qid}
        for m in GATE_METRICS:
            bv, cv = float(base_map[qid][m]), float(cand_map[qid][m])
            sym = "▲" if cv > bv else ("▼" if cv < bv else "=")
            row[m] = f"{bv:.2f}→{cv:.2f} ({sym})"
        row["tok_delta"] = cand_map[qid]["total_tokens"] - base_map[qid]["total_tokens"]
        rows.append(row)
    return pd.DataFrame(rows)
