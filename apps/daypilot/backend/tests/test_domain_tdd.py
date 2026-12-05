"""06강 TDD 핵심 예제 — 도메인 스케줄러 경계값 및 일괄 정리 2단계 확인 임계치 단위 테스트."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from daypilot.domain.scheduler import (
    detect_time_conflicts,
    requires_bulk_confirmation,
    validate_subtask_deadlines,
)
from daypilot.schemas.models import SuggestedSubtask, TaskPriority, TimeBlockRead

KST = ZoneInfo("Asia/Seoul")


def _make_block(block_id: str, title: str, start_hm: str, end_hm: str) -> TimeBlockRead:
    s_hour, s_min = map(int, start_hm.split(":"))
    e_hour, e_min = map(int, end_hm.split(":"))
    return TimeBlockRead(
        id=block_id,
        user_id="demo-alice",
        task_id=None,
        title=title,
        start_at=datetime(2026, 12, 1, s_hour, s_min, tzinfo=KST),
        end_at=datetime(2026, 12, 1, e_hour, e_min, tzinfo=KST),
        created_at=datetime(2026, 12, 1, 8, 0, tzinfo=KST),
    )


def test_touching_boundaries_are_not_conflicts() -> None:
    existing = [_make_block("blk-1", "오전 아키텍처 설계", "10:00", "11:00")]

    # 뒤쪽 끝점 맞닿음 (11:00 == 11:00)
    after_touch = detect_time_conflicts(
        datetime(2026, 12, 1, 11, 0, tzinfo=KST),
        datetime(2026, 12, 1, 12, 0, tzinfo=KST),
        existing,
    )
    assert after_touch == []

    # 앞쪽 끝점 맞닿음 (09:00~10:00 vs 10:00~11:00)
    before_touch = detect_time_conflicts(
        datetime(2026, 12, 1, 9, 0, tzinfo=KST),
        datetime(2026, 12, 1, 10, 0, tzinfo=KST),
        existing,
    )
    assert before_touch == []


def test_one_minute_overlap_and_contained_interval_detected() -> None:
    existing = [
        _make_block("blk-1", "설계 리뷰", "10:00", "11:00"),
        _make_block("blk-2", "코드 구현", "11:00", "12:00"),
    ]

    one_min = detect_time_conflicts(
        datetime(2026, 12, 1, 10, 59, tzinfo=KST),
        datetime(2026, 12, 1, 11, 0, tzinfo=KST),
        existing,
    )
    assert len(one_min) == 1
    assert one_min[0].existing_block_id == "blk-1"
    assert one_min[0].overlap_minutes == 1

    spanning_both = detect_time_conflicts(
        datetime(2026, 12, 1, 10, 30, tzinfo=KST),
        datetime(2026, 12, 1, 11, 15, tzinfo=KST),
        existing,
    )
    assert [c.existing_block_id for c in spanning_both] == ["blk-1", "blk-2"]
    assert [c.overlap_minutes for c in spanning_both] == [30, 15]


def test_fractional_second_overlap_rounds_up_to_next_minute() -> None:
    existing = [_make_block("blk-1", "설계 리뷰", "10:00", "11:00")]
    block_end = datetime(2026, 12, 1, 11, 0, tzinfo=KST)
    after_block = datetime(2026, 12, 1, 11, 30, tzinfo=KST)

    # (겹친 초, 올림한 분): 정수 초 가정 수식 (seconds + 59) // 60 은 60.5초를 1분으로 잘못 계산한다.
    cases = [(0.5, 1), (60.0, 1), (60.5, 2), (120.000001, 3)]
    for overlap_seconds, expected_minutes in cases:
        conflicts = detect_time_conflicts(
            block_end - timedelta(seconds=overlap_seconds),
            after_block,
            existing,
        )
        assert [c.overlap_minutes for c in conflicts] == [expected_minutes], overlap_seconds


def test_invalid_or_naive_datetimes_raise_value_error() -> None:
    with pytest.raises(ValueError, match="타임존"):
        detect_time_conflicts(
            datetime(2026, 12, 1, 10, 0),
            datetime(2026, 12, 1, 11, 0),
            [],
        )

    with pytest.raises(ValueError, match="end_at"):
        detect_time_conflicts(
            datetime(2026, 12, 1, 11, 0, tzinfo=KST),
            datetime(2026, 12, 1, 11, 0, tzinfo=KST),
            [],
        )


def test_validate_subtask_deadlines_enforces_goal_due_date() -> None:
    goal_due = date(2026, 12, 10)
    ok_subtasks = [
        SuggestedSubtask(title="요구사항 정리", priority=TaskPriority.HIGH, estimated_minutes=45, due_date=date(2026, 12, 5)),
        SuggestedSubtask(title="통합 검증", priority=TaskPriority.MEDIUM, estimated_minutes=60, due_date=date(2026, 12, 10)),
    ]
    assert len(validate_subtask_deadlines(ok_subtasks, goal_due)) == 2

    late_subtasks = [
        SuggestedSubtask(title="지연된 할일", priority=TaskPriority.LOW, estimated_minutes=30, due_date=date(2026, 12, 11)),
    ]
    with pytest.raises(ValueError, match="초과"):
        validate_subtask_deadlines(late_subtasks, goal_due)

    with pytest.raises(ValueError, match="최소 1개"):
        validate_subtask_deadlines([], goal_due)


@pytest.mark.parametrize(
    ("unfinished_count", "expected"),
    [(0, False), (1, False), (2, False), (3, True), (5, True)],
)
def test_requires_bulk_confirmation_threshold_boundary(unfinished_count: int, expected: bool) -> None:
    assert requires_bulk_confirmation(unfinished_count, threshold=3) is expected
