"""DayPilot 도메인 스케줄러 & 일괄 정리 확인 정책 규칙 (외부 I/O 의존성 0)."""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import date, datetime

from daypilot.schemas.models import (
    ConflictItem,
    SuggestedSubtask,
    TimeBlockRead,
    ensure_kst_datetime,
)


def detect_time_conflicts(
    candidate_start: datetime,
    candidate_end: datetime,
    existing_blocks: Sequence[TimeBlockRead],
) -> list[ConflictItem]:
    """신규 일정 구간과 기존 TimeBlock 목록 사이의 실제 시간 겹침만 탐지한다.

    불변식:
    - 타임존 인지(Asia/Seoul) 시각만 허용하며 `candidate_end > candidate_start` 필수
    - 끝점만 맞닿은 구간(`candidate_start == block.end_at` 또는 `candidate_end == block.start_at`)은 충돌 아님
    - `overlap_minutes`는 겹친 시간을 분 단위로 올림한 값(소수 초 포함: 60.5초 겹침은 2분)
    """
    cand_start = ensure_kst_datetime(candidate_start)
    cand_end = ensure_kst_datetime(candidate_end)
    if cand_end <= cand_start:
        raise ValueError("end_at은 반드시 start_at보다 뒤여야 합니다.")

    conflicts: list[ConflictItem] = []
    for block in existing_blocks:
        blk_start = ensure_kst_datetime(block.start_at)
        blk_end = ensure_kst_datetime(block.end_at)
        # 반열린 구간([start, end)) 교집합 판정: 끝점 접촉(cand_start == blk_end)은 제외하고 실제 겹침만 포착
        if cand_start < blk_end and cand_end > blk_start:
            overlap_start = max(cand_start, blk_start)
            overlap_end = min(cand_end, blk_end)
            overlap_seconds = (overlap_end - overlap_start).total_seconds()
            # 분 단위 올림: (seconds + 59) // 60 은 정수 초에서만 맞고 60.5초를 1분으로 잘못 계산한다.
            overlap_minutes = math.ceil(overlap_seconds / 60)
            conflicts.append(
                ConflictItem(
                    existing_block_id=block.id,
                    existing_title=block.title,
                    existing_start_at=blk_start,
                    existing_end_at=blk_end,
                    overlap_minutes=overlap_minutes,
                )
            )
    return conflicts


def validate_subtask_deadlines(
    subtasks: Sequence[SuggestedSubtask],
    goal_due_date: date,
) -> list[SuggestedSubtask]:
    """분해된 하위 할일이 비어 있지 않고 상위 목표 마감일 이내인지 검증한다."""
    if not subtasks:
        raise ValueError("최소 1개 이상의 하위 할일(SuggestedSubtask)이 필요합니다.")

    validated: list[SuggestedSubtask] = []
    for item in subtasks:
        if item.due_date > goal_due_date:
            raise ValueError(
                f"하위 할일 '{item.title}'의 마감일({item.due_date})이 상위 목표 마감일({goal_due_date})을 초과합니다."
            )
        if item.estimated_minutes <= 0:
            raise ValueError("estimated_minutes는 양수여야 합니다.")
        validated.append(item)
    return validated


def requires_bulk_confirmation(unfinished_count: int, threshold: int = 3) -> bool:
    """미완료 할일 개수가 임계치(기본 3건) 이상이면 파괴적 일괄 정리 2단계 확인을 요구한다."""
    if unfinished_count < 0:
        raise ValueError("unfinished_count는 음수일 수 없습니다.")
    if threshold < 1:
        raise ValueError("threshold는 1 이상이어야 합니다.")
    return unfinished_count >= threshold
