"""05강 ANALYZE -> PRESERVE -> IMPROVE 실습용 레거시 특성화 테스트 (Characterization Test)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_LEGACY_DIR = Path(__file__).resolve().parent
if str(_LEGACY_DIR) not in sys.path:
    sys.path.insert(0, str(_LEGACY_DIR))

import messy_daypilot_monolith as legacy


@pytest.fixture(autouse=True)
def _clean_legacy_globals() -> None:
    """각 테스트 전후로 레거시 전역 리스트 오염을 격리한다."""
    legacy.reset_legacy_state()
    yield
    legacy.reset_legacy_state()


def test_characterize_goal_split_populates_three_open_items() -> None:
    items = legacy.quick_split_goal("분기 기술 발표 준비", "2026-12-10", focus_hrs=3)

    assert len(items) == 3
    assert len(legacy.GLOBAL_TODOS) == 3
    assert [row["id"] for row in items] == ["todo-1", "todo-2", "todo-3"]
    assert all(row["todo_state"] == "open" for row in items)
    assert all(row["mins"] == 60 for row in items)


def test_characterize_state_aliases_and_digest_counts() -> None:
    items = legacy.quick_split_goal("API 문서 개편", "2026-12-15")
    legacy.change_item_state(items[0]["id"], "IN_PROGRESS")
    legacy.change_item_state(items[1]["id"], "DONE")
    legacy.add_slot_and_render_banner("오전 집중 코딩", "2026-12-01", "09:00", "11:00")

    digest = legacy.build_legacy_digest("2026-12-01")
    assert digest == "[2026-12-01 요약] 일정 1개 | 대기 1건 · 진행 1건 · 완료 1건"


def test_characterize_slot_touching_boundary_vs_overlap_banner() -> None:
    first = legacy.add_slot_and_render_banner("설계 리뷰", "2026-12-01", "10:00", "11:00")
    touching = legacy.add_slot_and_render_banner("구현 스프린트", "2026-12-01", "11:00", "12:00")
    overlapping = legacy.add_slot_and_render_banner("긴급 미팅", "2026-12-01", "10:30", "11:30")

    assert first == "[OK] '설계 리뷰' 등록됨 (2026-12-01 10:00~11:00)"
    assert touching == "[OK] '구현 스프린트' 등록됨 (2026-12-01 11:00~12:00)"
    assert overlapping == "[WARN] '긴급 미팅' 등록됨 (충돌 2건: 설계 리뷰(10:00~11:00), 구현 스프린트(11:00~12:00))"

    with pytest.raises(ValueError, match="greater than"):
        legacy.add_slot_and_render_banner("역전된 블록", "2026-12-01", "14:00", "13:00")


def test_characterize_purge_threshold_and_confirmation_behavior() -> None:
    items = legacy.quick_split_goal("릴리즈 점검", "2026-12-20")

    # 미완료 3건일 때 human_ok=False 이면 삭제 보류
    blocked = legacy.purge_items(include_open=True, human_ok=False)
    assert blocked == {
        "status": "CONFIRM_REQUIRED",
        "deleted": 0,
        "unfinished_cnt": 3,
        "remaining": 3,
    }

    # 1건을 완료로 바꾸면 미완료가 2건(<3)이 되어 done_only 시 완료 1건만 삭제
    legacy.change_item_state(items[0]["id"], "finished")
    done_only = legacy.purge_items(include_open=False)
    assert done_only == {"status": "PURGED_DONE_ONLY", "deleted": 1, "remaining": 2}

    # 미완료 2건(<3)일 때는 human_ok=False 여도 전체 삭제 실행
    purged_two = legacy.purge_items(include_open=True, human_ok=False)
    assert purged_two == {"status": "PURGED_ALL", "deleted": 2, "remaining": 0}


def test_characterize_purge_three_unfinished_with_human_approval() -> None:
    legacy.quick_split_goal("보안 감사 대응", "2026-12-22")
    approved = legacy.purge_items(include_open=True, human_ok=True)
    assert approved == {"status": "PURGED_ALL", "deleted": 3, "remaining": 0}
