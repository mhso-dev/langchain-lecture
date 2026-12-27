"""검색 품질 지표(retrieval_metrics): Unit 03-13 · 13b · 13c · 14에서 반복 정의하던 지표 함수를 한 곳에 모았습니다.

    from langchain_lecture.retrieval_metrics import hit_at_k, recall_at_k, reciprocal_rank_at_k, evaluate_retriever_on_golden

평가 문항(item) dict는 아래 3가지 정답 표기 중 하나를 가지면 됩니다.
- ``"expected_chunk_ids": ["freshmarket_p100_guide_v2_v2.0_p1_c009", ...]``  (03-13 · 13b · 14)
- ``"expected_id": "freshmarket_p100_guide_v2_v2.0_p1_c010"``                (03-13c 단일 정답)
- ``"expected_source": "...pdf"`` + ``"must_have": "원문 문구"``             (실행 시 ``find_chunk_id``로 ID를 찾음)

쪽 단위 지표(``page_recall_at_k``)는 ``"expected_source"`` + ``"expected_pages"``를 씁니다(골든 데이터셋 원본 필드).

모든 함수는 순위를 **1부터** 셉니다(1등 = rank 1). ``docs``는 검색기가 돌려준 ``Document`` 리스트(점수 높은 순)입니다.
"""

from __future__ import annotations

import math
from typing import Any, Callable, Iterable, Sequence

__all__ = [
    "chunk_id_of",
    "expected_chunk_ids",
    "is_relevant_chunk",
    "first_hit_rank",
    "hit_at_k",
    "recall_at_k",
    "page_recall_at_k",
    "precision_at_k",
    "reciprocal_rank_at_k",
    "mrr_at_k",
    "ndcg_at_k",
    "find_chunk_id",
    "matches_must_have",
    "attach_expected_chunk_ids",
    "resolve_must_have_items",
    "load_dev_eval_items",
    "evaluate_retriever_on_golden",
]


# ---------------------------------------------------------------------------
# 1. 정답 판정 기본 도우미
# ---------------------------------------------------------------------------


def chunk_id_of(doc: Any) -> str | None:
    """검색 결과 Document에서 ``metadata["chunk_id"]``를 꺼냅니다(없으면 None)."""
    meta = getattr(doc, "metadata", None) or (doc.get("metadata") if isinstance(doc, dict) else None) or {}
    cid = meta.get("chunk_id")
    return str(cid) if cid else None


def expected_chunk_ids(item: dict[str, Any]) -> set[str]:
    """평가 문항에서 정답 chunk_id 집합을 꺼냅니다(``expected_chunk_ids`` 리스트 또는 ``expected_id`` 단일 값)."""
    if item.get("expected_chunk_ids"):
        return {str(x) for x in item["expected_chunk_ids"]}
    if item.get("expected_id"):
        return {str(item["expected_id"])}
    return set()


def is_relevant_chunk(doc: Any, item: dict[str, Any]) -> bool:
    """검색된 청크의 chunk_id가 이 문항의 정답 집합에 들어 있는지 판정합니다."""
    return chunk_id_of(doc) in expected_chunk_ids(item)


def first_hit_rank(docs: Sequence[Any], item: dict[str, Any], k: int | None = None) -> int | None:
    """정답 청크가 **처음** 등장하는 순위(1부터)를 돌려줍니다. 상위 ``k``개 안에 없으면 None."""
    window = docs if k is None else docs[:k]
    for rank, doc in enumerate(window, 1):
        if is_relevant_chunk(doc, item):
            return rank
    return None


# ---------------------------------------------------------------------------
# 2. 문항 1개 단위 지표
# ---------------------------------------------------------------------------


def hit_at_k(docs: Sequence[Any], item: dict[str, Any], k: int = 3) -> float:
    """Hit@K: 상위 k개 안에 정답이 **하나라도** 있으면 1.0, 없으면 0.0."""
    return 1.0 if first_hit_rank(docs, item, k) is not None else 0.0


def recall_at_k(docs: Sequence[Any], item: dict[str, Any], k: int = 3) -> float:
    """Chunk-Recall@K: 정답 청크 중 상위 k개 안에 회수된 **비율** = |정답 ∩ 검색| / |정답|.

    같은 청크가 두 번 검색되어도 집합(set)으로 중복을 제거하므로 한 번만 셉니다.
    """
    expected = expected_chunk_ids(item)
    if not expected:
        return 0.0
    retrieved = {cid for cid in (chunk_id_of(d) for d in docs[:k]) if cid}
    return len(expected & retrieved) / len(expected)


def page_recall_at_k(docs: Sequence[Any], item: dict[str, Any], k: int = 3) -> float:
    """Page-Recall@K: 정답 **쪽**(source_file, page_num) 중 상위 k개 안에 회수된 비율(보조 지표).

    한 쪽 안에 정답 문단이 2개면 1개만 찾아도 1.0이 되는 "착시"가 있으니 Chunk-Recall과 함께 보세요.
    """
    source = item.get("expected_source")
    expected = {(source, int(p)) for p in item.get("expected_pages", [])}
    if not expected:
        return 0.0
    retrieved = set()
    for d in docs[:k]:
        meta = getattr(d, "metadata", {}) or {}
        try:
            retrieved.add((meta.get("source_file"), int(meta.get("page_num", -1))))
        except (TypeError, ValueError):
            continue
    return len(expected & retrieved) / len(expected)


def precision_at_k(docs: Sequence[Any], item: dict[str, Any], k: int = 3) -> float:
    """Precision@K: 상위 k개 중 정답 청크가 차지하는 비율 = (정답 개수) / k.

    k보다 적게 검색되었으면 실제 검색 개수로 나눕니다(빈 결과는 0.0).
    """
    window = list(docs[:k])
    if not window:
        return 0.0
    expected = expected_chunk_ids(item)
    hits = sum(1 for d in window if chunk_id_of(d) in expected)
    return hits / len(window)


def reciprocal_rank_at_k(docs: Sequence[Any], item: dict[str, Any], k: int = 3) -> float:
    """RR@K: 상위 k개 안 첫 정답 순위 r의 역수(1/r). 없으면 0.0. (여러 문항 평균 = MRR@K)"""
    rank = first_hit_rank(docs, item, k)
    return (1.0 / rank) if rank is not None else 0.0


def ndcg_at_k(docs: Sequence[Any], item: dict[str, Any], k: int = 3) -> float:
    """nDCG@K(이진 관련도): 정답이 위쪽 순위에 있을수록 높은 점수(0.0~1.0).

    DCG = Σ 1/log2(순위+1) (정답 위치만 합산, 같은 청크 중복은 1번만), IDCG = 정답이 1등부터 꽉 찬 이상적인 DCG.
    """
    expected = expected_chunk_ids(item)
    if not expected:
        return 0.0
    seen: set[str] = set()
    dcg = 0.0
    for rank, d in enumerate(docs[:k], 1):
        cid = chunk_id_of(d)
        if cid in expected and cid not in seen:
            seen.add(cid)
            dcg += 1.0 / math.log2(rank + 1)
    ideal = sum(1.0 / math.log2(r + 1) for r in range(1, min(len(expected), k) + 1))
    return dcg / ideal if ideal else 0.0


# ---------------------------------------------------------------------------
# 3. 여러 문항 평균
# ---------------------------------------------------------------------------


def mrr_at_k(results_by_qid: dict[str, Sequence[Any]], items: Iterable[dict[str, Any]], k: int = 3) -> float:
    """MRR@K: 문항별 RR@K의 평균. ``results_by_qid``는 ``{문항 id: 검색 결과 docs}``입니다.

    ⚠️ K로 잘라서 계산하므로 K 밖(예: 5등)의 정답은 0점입니다(절단 MRR).
    """
    items = list(items)
    if not items:
        return 0.0
    return sum(reciprocal_rank_at_k(results_by_qid.get(it["id"], []), it, k) for it in items) / len(items)


# ---------------------------------------------------------------------------
# 4. must_have 문구 / chunk_id 매칭 도우미
# ---------------------------------------------------------------------------


def _flat(text: str) -> str:
    """줄바꿈·연속 공백을 공백 1칸으로 펴서 PDF 줄바꿈 때문에 문구 검색이 실패하지 않게 합니다."""
    return " ".join(str(text).split())


def matches_must_have(doc: Any, must_have: str, source_file: str | None = None) -> bool:
    """청크 본문에 ``must_have`` 문구가 있는지(공백 정규화 후) 확인합니다. ``source_file``이 있으면 파일도 맞아야 합니다."""
    meta = getattr(doc, "metadata", {}) or {}
    if source_file and meta.get("source_file") != source_file:
        return False
    return _flat(must_have) in _flat(getattr(doc, "page_content", ""))


def find_chunk_id(chunks: Sequence[Any], source_file: str, must_have: str) -> str:
    """분할된 청크 목록에서 ``source_file``의 ``must_have`` 문구를 담은 **첫 청크**의 chunk_id를 찾습니다.

    청크 크기(300/50 · 210/20 등)를 바꾸면 chunk_id 번호가 달라지므로, 정답을 ID로 하드코딩하지 않고
    "어느 파일의 어떤 문구"로 적어 두었다가 실행할 때 찾는 방식입니다(Unit 03-13c).

    Raises:
        KeyError: 해당 문구를 담은 청크가 없을 때
    """
    for c in chunks:
        if matches_must_have(c, must_have, source_file):
            cid = chunk_id_of(c)
            if cid:
                return cid
    raise KeyError((source_file, must_have))


def attach_expected_chunk_ids(items: Iterable[dict[str, Any]], mapping: dict[str, Sequence[str]], chunk_by_id: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """문항 리스트에 ``mapping[문항 id]``를 ``expected_chunk_ids``로 붙인 **복사본**을 돌려줍니다.

    ``chunk_by_id``(``{chunk_id: Document}``)를 주면 모든 정답 ID가 실제 색인에 존재하는지,
    파일명·쪽수가 문항의 ``expected_source``·``expected_pages``와 맞는지까지 검사합니다(무결성 검증).
    """
    out = []
    for item in items:
        row = dict(item)
        cids = list(mapping[row["id"]])
        if chunk_by_id is not None:
            for cid in cids:
                if cid not in chunk_by_id:
                    raise KeyError(f"존재하지 않는 chunk_id: {cid}")
                meta = getattr(chunk_by_id[cid], "metadata", {}) or {}
                if row.get("expected_source") and meta.get("source_file") != row["expected_source"]:
                    raise ValueError(f"{row['id']}: {cid}의 파일({meta.get('source_file')}) ≠ 기대 파일({row['expected_source']})")
                if row.get("expected_pages") and meta.get("page_num") not in row["expected_pages"]:
                    raise ValueError(f"{row['id']}: {cid}의 쪽({meta.get('page_num')}) ∉ 기대 쪽{row['expected_pages']}")
        row["expected_chunk_ids"] = cids
        out.append(row)
    return out


def resolve_must_have_items(items: Iterable[dict[str, Any]], chunks: Sequence[Any]) -> list[dict[str, Any]]:
    """``expected_source`` + ``must_have``로 적힌 문항에 실제 ``expected_id``를 채운 복사본을 돌려줍니다(03-13c)."""
    out = []
    for item in items:
        row = dict(item)
        if not row.get("expected_id") and row.get("must_have"):
            row["expected_id"] = find_chunk_id(chunks, row["expected_source"], row["must_have"])
        out.append(row)
    return out


def load_dev_eval_items(chunk_by_id: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """골든 데이터셋의 dev 답변 가능 6문항(Q01~Q06)에 정답 chunk_id(300/50 분할 기준)를 붙여 돌려줍니다.

    Unit 03-13 · 03-14 첫 셀의 36줄짜리 "평가셋 + 정답 ID 사전" 코드를 1줄로 바꿉니다.

    Example:
        >>> eval_items = load_dev_eval_items(chunk_by_id)   # 무결성 검증 포함
    """
    from langchain_lecture.nb_helpers import load_json_data

    golden = load_json_data("eval/rag_golden_dataset.json")
    mapping = load_json_data("eval/unit03_expected_chunk_ids.json")["expected_chunk_ids_by_q"]
    dev = [x for x in golden if x["split"] == "dev" and not x["should_abstain"]]
    return attach_expected_chunk_ids(dev, mapping, chunk_by_id)


# ---------------------------------------------------------------------------
# 5. 검색기 일괄 평가
# ---------------------------------------------------------------------------


def evaluate_retriever_on_golden(
    search_fn: Callable[[str], Sequence[Any]] | Callable[[dict[str, Any]], Sequence[Any]],
    items: Iterable[dict[str, Any]],
    k: int = 3,
    *,
    pass_item: bool = False,
    verbose: bool = False,
) -> dict[str, Any]:
    """검색 함수 하나를 평가셋 전체에 돌려 문항별 지표와 평균을 한 번에 계산합니다.

    Args:
        search_fn: 질문 문자열을 받아 Document 리스트를 돌려주는 함수
            (예: ``lambda q: vectorstore.similarity_search(q, k=10)``).
            ``pass_item=True``면 질문 대신 문항 dict 전체를 넘깁니다(문항별 메타데이터 필터를 쓸 때).
        items: 평가 문항 리스트(``id``, ``question`` + 정답 표기 필드)
        k: 지표를 자를 순위(Hit@K · Recall@K · MRR@K · nDCG@K)
        verbose: True면 문항별 성적표를 출력합니다

    Returns:
        ``{"rows": [문항별 dict], "summary": {"hit": .., "recall": .., "page_recall": .., "precision": .., "mrr": .., "ndcg": ..},
        "results_by_qid": {id: docs}}``
    """
    rows: list[dict[str, Any]] = []
    results_by_qid: dict[str, list[Any]] = {}
    for item in items:
        docs = list(search_fn(item if pass_item else item["question"]))
        results_by_qid[item["id"]] = docs
        has_pages = bool(item.get("expected_pages"))
        rows.append(
            {
                "id": item["id"],
                "first_rank": first_hit_rank(docs, item),
                "hit": hit_at_k(docs, item, k),
                "recall": recall_at_k(docs, item, k),
                "page_recall": page_recall_at_k(docs, item, k) if has_pages else None,
                "precision": precision_at_k(docs, item, k),
                "rr": reciprocal_rank_at_k(docs, item, k),
                "ndcg": ndcg_at_k(docs, item, k),
            }
        )
    n = len(rows) or 1

    def _avg(key: str) -> float | None:
        vals = [r[key] for r in rows if r[key] is not None]
        return round(sum(vals) / len(vals), 4) if vals else None

    summary = {
        "k": k,
        "n": len(rows),
        "hit": _avg("hit"),
        "recall": _avg("recall"),
        "page_recall": _avg("page_recall"),
        "precision": _avg("precision"),
        "mrr": round(sum(r["rr"] for r in rows) / n, 4),
        "ndcg": _avg("ndcg"),
    }
    if verbose:
        print(f"문항 | 첫 정답 순위 | Hit@{k} | Recall@{k} | RR@{k} | nDCG@{k}")
        for r in rows:
            print(f"{r['id']:>4} | {str(r['first_rank']):^11} | {r['hit']:.2f} | {r['recall']:.2f} | {r['rr']:.2f} | {r['ndcg']:.2f}")
        print(f"평균 | Hit={summary['hit']} · Recall={summary['recall']} · MRR={summary['mrr']} · nDCG={summary['ndcg']}")
    return {"rows": rows, "summary": summary, "results_by_qid": results_by_qid}
