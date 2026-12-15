"""Unit 06 MP-09 Fail-Closed 평가 데이터프레임 무결성·변조 방어 보조 모듈.

`notebooks/unit-06/mp09_rag_audit_ragas_and_ship_hold_report.ipynb` 본문에서
반복되는 스키마·중복·누락·NaN·점수 범위·메타데이터 변조 방어 로직을 분리해
학습자가 핵심 게이트(반올림 전 원점수 평균 → VETO → 회귀 검사 → SHIP/HOLD)에
집중할 수 있도록 돕습니다.
"""

from __future__ import annotations

import math
from typing import Any

import pandas as pd

REQUIRED_GATE_COLUMNS: set[str] = {
    "id",
    "type",
    "veto",
    "citation_acc",
    "abstain_acc",
    "judge_grounded",
    "ragas_faith",
    "ragas_recall",
}


def _is_finite_number(val: Any) -> bool:
    if val is None or isinstance(val, bool):
        return False
    try:
        fval = float(val)
    except (TypeError, ValueError):
        return False
    return math.isfinite(fval)


def _is_valid_score(val: Any) -> bool:
    return _is_finite_number(val) and 0.0 <= float(val) <= 1.0


def _safe_mean(series: pd.Series) -> float:
    """반올림 전 원점수(raw float) 평균을 반환합니다(임계치 비교 오승인 방지)."""
    vals = [float(v) for v in series.tolist() if _is_finite_number(v)]
    if not vals:
        return float("nan")
    return sum(vals) / len(vals)


def _validate_eval_df(
    df: pd.DataFrame | None,
    label: str,
    expected_ids: list[str],
    golden_meta: dict[str, tuple[str, bool]],
) -> list[str]:
    """Fail-Closed 데이터 무결성 검증: 빈 표·컬럼 누락·중복/누락 ID·메타 변조·비유한/범위 이탈 탐지."""
    errors: list[str] = []
    if df is None or len(df) == 0:
        return [f"{label}: 빈 평가 결과표(0행)"]
    missing_cols = sorted(REQUIRED_GATE_COLUMNS - set(df.columns))
    if missing_cols:
        return [f"{label}: 필수 컬럼 누락 {missing_cols}"]

    ids = df["id"].tolist()
    if len(ids) != len(set(ids)):
        dups = sorted({qid for qid in ids if ids.count(qid) > 1})
        errors.append(f"{label}: 중복 문항 ID 발견 {dups}")

    expected_set, actual_set = set(expected_ids), set(ids)
    missing_ids = sorted(expected_set - actual_set)
    extra_ids = sorted(actual_set - expected_set)
    if missing_ids:
        errors.append(f"{label}: 골든셋 문항 누락 {missing_ids}")
    if extra_ids:
        errors.append(f"{label}: 골든셋 외 문항 혼입 {extra_ids}")

    # 원본 GOLDEN_SET 기준 (type, veto) 강제 대조 + 필수 수치의 유한값 및 [0.0, 1.0] 범위 검증
    non_abstain_count = 0
    for _, row in df.iterrows():
        qid = row["id"]
        if qid in golden_meta:
            exp_type, exp_veto = golden_meta[qid]
            actual_type, actual_veto_raw = str(row["type"]), row["veto"]
            actual_veto_valid = isinstance(actual_veto_raw, bool) or (
                type(actual_veto_raw).__name__ == "bool_"
            )
            if actual_type != exp_type or (not actual_veto_valid) or bool(actual_veto_raw) != exp_veto:
                errors.append(
                    f"{label}: {qid} 메타데이터 변조 감지 "
                    f"(기대 type={exp_type}, veto={exp_veto} / 실제 type={actual_type}, veto={actual_veto_raw})"
                )
            is_abstain = exp_type == "abstain"
        else:
            is_abstain = str(row["type"]) == "abstain"

        required_cols = ["citation_acc", "abstain_acc", "judge_grounded"]
        if not is_abstain:
            non_abstain_count += 1
            required_cols.extend(["ragas_faith", "ragas_recall"])
        for col in required_cols:
            val = row[col]
            if not _is_finite_number(val):
                errors.append(f"{label}: {qid}.{col} 비유한값({val})")
            elif not _is_valid_score(val):
                errors.append(f"{label}: {qid}.{col} 허용 범위 [0.0, 1.0] 이탈({val})")

    if non_abstain_count == 0:
        errors.append(f"{label}: 응답/VETO 평가 문항이 0건으로 RAGAS 지표를 계산할 수 없음")
    return errors


# 공개 별칭 (선택적 사용)
is_finite_number = _is_finite_number
is_valid_score = _is_valid_score
safe_mean = _safe_mean
validate_eval_df = _validate_eval_df

__all__ = [
    "REQUIRED_GATE_COLUMNS",
    "_is_finite_number",
    "_is_valid_score",
    "_safe_mean",
    "_validate_eval_df",
    "is_finite_number",
    "is_valid_score",
    "safe_mean",
    "validate_eval_df",
]
