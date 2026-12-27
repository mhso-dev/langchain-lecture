"""05강 브라운필드 리팩터링 실습용 레거시 모놀리스 (`messy_daypilot_monolith.py`).

주의: 이 파일은 계획 없이 프롬프트 누적으로 작성된 전형적인 '바이브코딩 부채'를 재현한 실습 대상입니다.
- 전역 가변 리스트(`GLOBAL_TODOS`, `GLOBAL_SLOTS`) 직접 변이
- 보편 언어 불일치(`todo_state`: 'open' / 'doing' / 'finished' / 'DONE' 혼용)
- 시간 충돌 계산과 배너 문자열 포매팅이 한 함수(`add_slot_and_render_banner`)에 강결합
- 일괄 삭제(`purge_items`) 시 미완료 건수 임계치와 승인 플래그 분기가 중첩 조건문으로 얽혀 있음
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

# 전역 상태 (멀티유저 격리 부재, 테스트 간 오염 위험)
GLOBAL_TODOS: list[dict[str, Any]] = []
GLOBAL_SLOTS: list[dict[str, Any]] = []
_SEQ_ID = 0


def reset_legacy_state() -> None:
    """전역 리스트와 시퀀스를 초기화한다."""
    global _SEQ_ID
    GLOBAL_TODOS.clear()
    GLOBAL_SLOTS.clear()
    _SEQ_ID = 0


def _next_id(prefix: str) -> str:
    global _SEQ_ID
    _SEQ_ID += 1
    return f"{prefix}-{_SEQ_ID}"


def quick_split_goal(goal_text: str, due_str: str, focus_hrs: int = 4) -> list[dict[str, Any]]:
    """목표 문자열을 임의 규칙으로 3개 할일로 쪼개 전역 리스트에 밀어 넣는다."""
    cleaned = (goal_text or "").strip()
    if not cleaned:
        raise ValueError("goal_text cannot be empty")

    # due_str 형식만 대략 확인 (타임존 누락 부채)
    datetime.strptime(due_str, "%Y-%m-%d")
    per_mins = max(25, int((focus_hrs * 60) / 3))

    templates = [
        (f"[범위정의] {cleaned} 요구사항 정리", "HIGH"),
        (f"[핵심실행] {cleaned} 초안 및 구현", "HIGH"),
        (f"[검증마무리] {cleaned} 자체 점검", "MEDIUM"),
    ]
    created: list[dict[str, Any]] = []
    for title, prio in templates:
        row = {
            "id": _next_id("todo"),
            "txt": title,
            "todo_state": "open",  # AGENTS.md의 TaskStatus('TODO')와 불일치!
            "prio": prio,
            "mins": per_mins,
            "due": due_str,
        }
        GLOBAL_TODOS.append(row)
        created.append(row)
    return created


def change_item_state(item_id: str, next_state: str) -> dict[str, Any]:
    """상태 문자열 표기가 제각각이어도 대충 매핑해 전역 항목을 덮어쓴다."""
    alias_map = {
        "open": "open",
        "TODO": "open",
        "doing": "doing",
        "IN_PROGRESS": "doing",
        "finished": "finished",
        "DONE": "finished",
    }
    if next_state not in alias_map:
        raise ValueError(f"unsupported state: {next_state}")

    for item in GLOBAL_TODOS:
        if item["id"] == item_id:
            item["todo_state"] = alias_map[next_state]
            return item
    raise KeyError(f"item not found: {item_id}")


def _to_minutes(hhmm: str) -> int:
    parts = hhmm.strip().split(":")
    if len(parts) != 2:
        raise ValueError(f"invalid HH:MM: {hhmm}")
    h, m = int(parts[0]), int(parts[1])
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError(f"out of range HH:MM: {hhmm}")
    return h * 60 + m


def add_slot_and_render_banner(label: str, day_str: str, start_hhmm: str, end_hhmm: str) -> str:
    """일정 슬롯을 추가하면서 충돌 판정과 UI 배너 문자열 생성을 한꺼번에 처리한다."""
    s_min = _to_minutes(start_hhmm)
    e_min = _to_minutes(end_hhmm)
    if e_min <= s_min:
        raise ValueError("end_hhmm must be greater than start_hhmm")

    clashes: list[str] = []
    for slot in GLOBAL_SLOTS:
        if slot["day"] != day_str:
            continue
        # 끝점 맞닿음(예: 10:00~11:00 직후 11:00~12:00)은 겹치지 않음
        if s_min < slot["e_min"] and e_min > slot["s_min"]:
            clashes.append(f"{slot['label']}({slot['start']}~{slot['end']})")

    new_slot = {
        "id": _next_id("slot"),
        "label": label,
        "day": day_str,
        "start": start_hhmm,
        "end": end_hhmm,
        "s_min": s_min,
        "e_min": e_min,
    }
    GLOBAL_SLOTS.append(new_slot)

    if clashes:
        joined = ", ".join(clashes)
        return f"[WARN] '{label}' 등록됨 (충돌 {len(clashes)}건: {joined})"
    return f"[OK] '{label}' 등록됨 ({day_str} {start_hhmm}~{end_hhmm})"


def purge_items(include_open: bool = False, human_ok: bool = False) -> dict[str, Any]:
    """할일 정리 함수 — 미완료 3건 이상일 때 승인 없이 삭제하지 않는 레거시 보호 분기."""
    unfinished = [t for t in GLOBAL_TODOS if t["todo_state"] in ("open", "doing")]
    finished = [t for t in GLOBAL_TODOS if t["todo_state"] in ("finished", "DONE")]

    if not include_open:
        removed = len(finished)
        GLOBAL_TODOS[:] = unfinished
        return {"status": "PURGED_DONE_ONLY", "deleted": removed, "remaining": len(GLOBAL_TODOS)}

    if len(unfinished) >= 3 and not human_ok:
        return {
            "status": "CONFIRM_REQUIRED",
            "deleted": 0,
            "unfinished_cnt": len(unfinished),
            "remaining": len(GLOBAL_TODOS),
        }

    removed_all = len(GLOBAL_TODOS)
    GLOBAL_TODOS.clear()
    return {"status": "PURGED_ALL", "deleted": removed_all, "remaining": 0}


def build_legacy_digest(day_str: str) -> str:
    """오늘 슬롯과 미완료 할일 개수를 문자열 요약으로 조합한다."""
    day_slots = [s for s in GLOBAL_SLOTS if s["day"] == day_str]
    open_cnt = sum(1 for t in GLOBAL_TODOS if t["todo_state"] == "open")
    doing_cnt = sum(1 for t in GLOBAL_TODOS if t["todo_state"] == "doing")
    done_cnt = sum(1 for t in GLOBAL_TODOS if t["todo_state"] == "finished")
    return (
        f"[{day_str} 요약] 일정 {len(day_slots)}개 | "
        f"대기 {open_cnt}건 · 진행 {doing_cnt}건 · 완료 {done_cnt}건"
    )
