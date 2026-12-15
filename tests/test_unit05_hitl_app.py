"""Unit 05-07 Streamlit 3버튼 HITL 데모 앱(apps/unit-05/00_hitl_time_travel_demo.py) AppTest 회귀 테스트.

노트북(notebooks/unit-05/07_checkpointer_and_threads.ipynb)에서 분리된 UI 위젯·원장 검증 스위트입니다.
허용(Approve) · 수정 후 허용(Edit) · 거절(Reject) 세 분기가 발송 원장과 거절 차단 기록을
정확히 격리하는지 헤드리스 AppTest로 확인합니다.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
APP_05_PATH = ROOT / "apps" / "unit-05" / "00_hitl_time_travel_demo.py"


def _run_hitl_ui_case(action: str, edited_text: str | None = None) -> dict:
    logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context").setLevel(
        logging.ERROR
    )
    at = AppTest.from_file(str(APP_05_PATH), default_timeout=15).run()
    assert not at.exception, f"초기 렌더링 오류: {at.exception}"

    at.button(key="btn_start").click().run()
    assert not at.exception, f"시작 버튼 클릭 오류: {at.exception}"

    if action == "approve":
        at.button(key="btn_approve").click().run()
    elif action == "edit":
        at.text_area(key="draft_input_demo-thread-1").set_value(
            edited_text or "[수정 공지]"
        ).run()
        at.button(key="btn_edit_approve").click().run()
    elif action == "reject":
        at.button(key="btn_reject").click().run()
    else:
        raise ValueError(f"알 수 없는 action: {action}")

    assert not at.exception, f"{action} 클릭 오류: {at.exception}"
    sent = list(at.session_state["sent_ledger"])
    rejected = list(at.session_state["rejected_ledger"])
    return {
        "action": action,
        "sent_count": len(sent),
        "rejected_count": len(rejected),
        "sent": sent,
        "rejected": rejected,
    }


def test_hitl_app_approve_records_one_sent_item() -> None:
    res = _run_hitl_ui_case("approve")
    assert res["sent_count"] == 1
    assert res["rejected_count"] == 0
    assert res["sent"][0]["decision"] == "approved"


def test_hitl_app_edit_updates_draft_and_sends_once() -> None:
    edited = "[수정 공지] 일요일 12:00 성수동 브런치 4명 확정"
    res = _run_hitl_ui_case("edit", edited_text=edited)
    assert res["sent_count"] == 1
    assert res["rejected_count"] == 0
    assert res["sent"][0]["decision"] == "edited"
    assert "일요일 12:00" in res["sent"][0]["draft"]


def test_hitl_app_reject_keeps_sent_ledger_empty() -> None:
    res = _run_hitl_ui_case("reject")
    assert res["sent_count"] == 0
    assert res["rejected_count"] == 1
    assert res["rejected"][0]["decision"] == "rejected"
