"""도메인 규칙의 인수 테스트 (제공 · 잠금 대상).

이 파일은 **고치지 않습니다.** 테스트가 실패하면 테스트가 아니라 board/domain.py를 고칩니다.
각 테스트의 설명 첫머리에 있는 REQ 번호는 specs/SPEC-001-handover-board/spec.md의 요구사항 번호입니다.
"""

from datetime import date

from board import domain

TODAY = date(2027, 4, 8)
NOTE = (domain.DATA_DIR / "handover" / "2027-04-07_night.md").read_text(encoding="utf-8")


def test_parse_note_reads_only_open_section():
    """REQ-01 '## 미결' 구역의 항목만 뽑는다(진행 중·주의·할 일은 뽑지 않는다)."""
    parsed = domain.parse_note(NOTE, "2027-04-07_night")
    assert [i["key"] for i in parsed["items"]] == ["CR-0407-02", "RN-2704-011"]
    assert parsed["author"] == "설태양" and parsed["receiver"] == "천하늘"


def test_parse_note_joins_indented_lines_and_strips_markup():
    """REQ-01 들여 쓴 줄은 앞 항목에 이어 붙이고, 굵게·백틱 표시는 지운다."""
    first = domain.parse_note(NOTE, "2027-04-07_night")["items"][0]
    assert "반려함" in first["text"] and "22시 10분" in first["text"]
    assert "**" not in first["text"] and "`" not in first["text"]


def test_parse_note_links_refs_in_order():
    """REQ-08 글에 나온 업무 번호를 나온 순서대로 연결한다."""
    first = domain.parse_note(NOTE, "2027-04-07_night")["items"][0]
    assert first["refs"] == ["CR-0407-02", "INC-2704-06"]
    assert domain.find_refs("RN-2704-008 재확인. RN-2704-008, BS-0408-05") == ["RN-2704-008", "BS-0408-05"]


def test_parse_note_key_without_ref_uses_note_and_order():
    """REQ-01 업무 번호가 없는 항목의 대표 번호는 '<글 이름>#<순번>'."""
    text = "- 작성: 천하늘(데스크) · 받는 사람: 설태양(편성)\n\n## 미결\n- 번호 없는 일\n- `RN-2704-008` 확인\n- 또 번호 없는 일\n\n## 주의\n- 뽑지 않는 줄\n"
    assert [i["key"] for i in domain.parse_note(text, "memo")["items"]] == ["memo#1", "RN-2704-008", "memo#3"]


def test_parse_note_without_open_section_is_empty():
    """REQ-01 '## 미결' 구역이 없으면 항목이 없다."""
    assert domain.parse_note("# 제목\n\n## 진행 중\n- 일\n", "x")["items"] == []


def test_mask_pii_hides_phone_and_email_only():
    """REQ-10 전화번호와 메일은 가리고 업무 번호는 그대로 둔다."""
    masked = domain.mask_pii("백나리 010-0000-0202 / nari@dalbit.example · RN-2704-008")
    assert "010-0000-0202" not in masked and "nari@dalbit.example" not in masked
    assert masked.count(domain.MASK) == 2 and "RN-2704-008" in masked


def test_parse_note_masks_contacts():
    """REQ-10 인수인계 글에 연락처가 있어도 항목 글에는 남지 않는다."""
    text = "- 작성: 천하늘(데스크) · 받는 사람: 설태양(편성)\n\n## 미결\n- `RN-2704-008` 백나리 010-0000-0202 로 다시 연락\n"
    item = domain.parse_note(text, "memo")["items"][0]
    assert "010-0000-0202" not in item["text"] and domain.MASK in item["text"]


def test_due_state_values():
    """REQ-04 REQ-07 기한 없음은 none, 오늘보다 이전은 overdue, 오늘은 아직 ok, 완료는 done."""
    assert domain.due_state(None, "open", TODAY) == "none"
    assert domain.due_state("", "open", TODAY) == "none"
    assert domain.due_state("2027-04-07", "open", TODAY) == "overdue"
    assert domain.due_state("2027-04-08", "open", TODAY) == "ok"
    assert domain.due_state("2027-04-07", "done", TODAY) == "done"


def test_sort_board_puts_missing_due_first_then_overdue():
    """REQ-04 REQ-07 기한 미정이 맨 위, 그다음 기한 지남, 기한 안, 완료 순."""
    items = [
        {"key": "D", "due": "2027-04-01", "status": "done"},
        {"key": "C", "due": "2027-04-09", "status": "open"},
        {"key": "B", "due": "2027-04-06", "status": "open"},
        {"key": "A2", "due": None, "status": "open"},
        {"key": "A1", "due": None, "status": "open"},
        {"key": "B0", "due": "2027-04-05", "status": "open"},
    ]
    out = domain.sort_board(items, TODAY)
    assert [r["key"] for r in out] == ["A1", "A2", "B0", "B", "C", "D"]
    assert [r["due_state"] for r in out] == ["none", "none", "overdue", "overdue", "ok", "done"]
    assert "due_state" not in items[0]  # 입력을 바꾸지 않는다


def test_completion_error_rules():
    """REQ-05 REQ-11 담당자가 아니면 NOT_OWNER, 이미 완료면 ALREADY_DONE(둘 다면 ALREADY_DONE)."""
    item = {"owner": "u_desk_haneul", "status": "open"}
    assert domain.completion_error(item, "u_desk_haneul") is None
    assert domain.completion_error(item, "u_mgr_bora") == "NOT_OWNER"
    assert domain.completion_error({**item, "status": "done"}, "u_desk_haneul") == "ALREADY_DONE"
    assert domain.completion_error({**item, "status": "done"}, "u_mgr_bora") == "ALREADY_DONE"
