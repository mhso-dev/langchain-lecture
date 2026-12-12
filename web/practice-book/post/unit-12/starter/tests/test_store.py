"""저장소의 인수 테스트 (제공 · 잠금 대상).

이 파일은 **고치지 않습니다.** 테스트가 실패하면 테스트가 아니라 board/store.py를 고칩니다.
"""

import sqlite3
import threading
import time
from datetime import date

import pytest

from board import domain
from board.store import BoardError, BoardStore

TODAY = date(2027, 4, 8)
DESK, MGR, SCHED, SOL = "u_desk_haneul", "u_mgr_bora", "u_sched_taeyang", "u_caption_sol"
NOTES = ["2027-04-06_day", "2027-04-06_night", "2027-04-07_day", "2027-04-07_night", "2027-04-08_day"]


def parsed(name: str) -> dict:
    return domain.parse_note((domain.DATA_DIR / "handover" / f"{name}.md").read_text(encoding="utf-8"), name)


@pytest.fixture
def store(tmp_path):
    ticks = iter(range(10_000))
    s = BoardStore(tmp_path / "board.db", clock=lambda: f"2027-04-08T22:{next(ticks) // 60:02d}:{next(ticks) % 60:02d}")
    yield s
    s.close()


@pytest.fixture
def full(store):
    for name in NOTES:
        store.import_note(parsed(name), DESK)
    return store


def by_key(store, key: str) -> dict:
    return next(r for r in store.board(TODAY) if r["key"] == key)


def test_import_creates_items_owned_by_receiver(store):
    """REQ-01 REQ-03 가져온 항목의 담당자는 글의 받는 사람이고 기한은 비어 있다."""
    result = store.import_note(parsed("2027-04-07_night"), DESK)
    assert result == {"already_imported": False, "created": 2, "carried": 0, "skipped_done": 0}
    rows = store.board(TODAY)
    assert {r["key"] for r in rows} == {"CR-0407-02", "RN-2704-011"}
    assert all(r["owner"] == DESK and r["due"] is None and r["due_state"] == "none" for r in rows)


def test_import_same_note_twice_changes_nothing(store):
    """REQ-01 같은 글을 다시 가져와도 항목도 이력도 늘지 않는다."""
    store.import_note(parsed("2027-04-07_night"), DESK)
    before = store.counts()
    assert store.import_note(parsed("2027-04-07_night"), DESK)["already_imported"] is True
    assert store.counts() == before


def test_same_key_is_carried_not_duplicated(full):
    """REQ-02 다섯 글에 되풀이된 번호는 항목 하나로 이어진다(미결 6건)."""
    assert full.counts()["open"] == 6
    item = by_key(full, "RN-2704-008")
    assert item["seen_count"] == 4 and item["source_note"] == "2027-04-08_day" and item["owner"] == SCHED
    assert [e["action"] for e in full.history(item["id"])] == ["created", "carried", "carried", "carried"]


def test_refs_are_linked(full):
    """REQ-08 항목에 업무 번호가 목록으로 연결된다."""
    assert by_key(full, "CR-0407-02")["refs"] == ["CR-0407-02", "INC-2704-06"]
    assert by_key(full, "INC-2704-08")["refs"] == ["INC-2704-08"]


def test_add_item_without_due_and_masks_contact(store):
    """REQ-13 REQ-10 직접 올리는 항목은 기한이 없어도 되고, 연락처는 가려서 저장한다."""
    item_id = store.add_item("권민재 팀장 010-0000-0201 로 반납 독촉", SCHED, None, DESK)
    item = store._item(item_id)
    assert item["key"] == "manual-1" and item["due"] is None and item["owner"] == SCHED
    assert "010-0000-0201" not in item["text"] and domain.MASK in item["text"]
    raw = sqlite3.connect(store.path).execute("SELECT group_concat(text) FROM items").fetchone()[0]
    assert "010-0000-0201" not in raw


def test_add_item_validates_input(store):
    """REQ-13 모르는 사용자·틀린 날짜·빈 글은 거절한다."""
    for args, code in ((("일", "u_nobody", None, DESK), "UNKNOWN_USER"), (("일", DESK, "4월 9일", DESK), "BAD_DATE"), (("  ", DESK, None, DESK), "EMPTY_TEXT")):
        with pytest.raises(BoardError) as err:
            store.add_item(*args)
        assert err.value.code == code
    assert store.counts()["open"] == 0


def test_set_due_moves_item_out_of_warning(full):
    """REQ-04 REQ-07 기한을 정하면 '기한 미정'에서 빠지고, 지난 날짜면 '기한 지남'이 된다."""
    item = by_key(full, "RN-2704-011")
    full.set_due(item["id"], "2027-04-09", DESK)
    assert by_key(full, "RN-2704-011")["due_state"] == "ok"
    full.set_due(item["id"], "2027-04-07", DESK)
    assert by_key(full, "RN-2704-011")["due_state"] == "overdue"
    states = [r["due_state"] for r in full.board(TODAY)]
    assert states == sorted(states, key=domain.DUE_ORDER.get) and states[0] == "none"
    with pytest.raises(BoardError) as err:
        full.set_due(item["id"], "내일", DESK)
    assert err.value.code == "BAD_DATE"


def test_only_owner_can_complete(full):
    """REQ-05 담당자가 아닌 사용자의 완료는 거절되고 상태가 바뀌지 않는다."""
    item = by_key(full, "RN-2704-008")
    with pytest.raises(BoardError) as err:
        full.complete(item["id"], MGR)
    assert err.value.code == "NOT_OWNER"
    assert by_key(full, "RN-2704-008")["status"] == "open"
    assert full.history(item["id"])[-1]["action"] == "complete_denied"


def test_complete_records_who_and_when(full):
    """REQ-06 완료하면 완료자와 시각이 남고 이력에 기록된다."""
    item = by_key(full, "RN-2704-008")
    done = full.complete(item["id"], SCHED)
    assert done["status"] == "done" and done["done_by"] == SCHED and done["done_at"].startswith("2027-04-08T22:")
    assert full.history(item["id"])[-1]["action"] == "completed"
    assert full.counts()["open"] == 5 and full.counts()["done"] == 1


def test_second_complete_is_rejected_and_recorded_once(full):
    """REQ-11 이미 완료된 항목의 완료 요청은 거절되고 완료 기록은 하나뿐이다."""
    item = by_key(full, "RN-2704-008")
    first = full.complete(item["id"], SCHED)
    with pytest.raises(BoardError) as err:
        full.complete(item["id"], SCHED)
    assert err.value.code == "ALREADY_DONE"
    actions = [e["action"] for e in full.history(item["id"])]
    assert actions.count("completed") == 1 and actions[-1] == "complete_denied"
    assert full._item(item["id"])["done_at"] == first["done_at"]


def test_concurrent_complete_records_once(full):
    """REQ-11 두 연결이 동시에 완료를 눌러도 한 번만 기록된다."""
    item = by_key(full, "RN-2704-011")
    other = BoardStore(full.path, clock=full.clock)
    barrier, results = threading.Barrier(2), []

    def press(s: BoardStore) -> None:
        barrier.wait()
        try:
            s.complete(item["id"], SCHED)
            results.append("ok")
        except BoardError as exc:
            results.append(exc.code)

    threads = [threading.Thread(target=press, args=(s,)) for s in (full, other)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    other.close()
    assert sorted(results) == ["ALREADY_DONE", "ok"]
    assert [e["action"] for e in full.history(item["id"])].count("completed") == 1


def test_items_and_events_cannot_be_deleted(full):
    """REQ-06 삭제 기능이 없고, SQL로 직접 지우려 해도 데이터베이스가 막는다."""
    assert not any(name.startswith(("delete", "remove")) for name in dir(full))
    for table in ("items", "events"):
        with pytest.raises(sqlite3.DatabaseError, match="NO_DELETE"):
            full.db.execute(f"DELETE FROM {table}")
    assert full.counts()["open"] == 6


def test_done_item_is_not_reopened_by_later_note(store):
    """REQ-02 완료한 항목이 뒤의 글에 또 나와도 다시 열리지 않는다."""
    store.import_note(parsed("2027-04-06_day"), DESK)
    item = by_key(store, "RN-2704-008")
    store.complete(item["id"], SCHED)
    result = store.import_note(parsed("2027-04-06_night"), DESK)
    assert result["skipped_done"] == 1 and result["created"] == 1
    assert by_key(store, "RN-2704-008")["status"] == "done"


def test_ack_only_by_receiver_and_once(full):
    """REQ-09 받는 사람만 '받았습니다'를 누를 수 있고, 확인하지 않은 글이 구별된다."""
    assert [n["note"] for n in full.notes() if not n["acked_by"]] == NOTES
    with pytest.raises(BoardError) as err:
        full.ack_note("2027-04-08_day", DESK)
    assert err.value.code == "NOT_RECEIVER"
    full.ack_note("2027-04-08_day", SCHED)
    note = next(n for n in full.notes() if n["note"] == "2027-04-08_day")
    assert note["acked_by"] == SCHED and note["acked_at"]
    with pytest.raises(BoardError) as err:
        full.ack_note("2027-04-08_day", SCHED)
    assert err.value.code == "ALREADY_ACKED"
    assert len([n for n in full.notes() if not n["acked_by"]]) == 4


def test_state_survives_reopen(full, tmp_path):
    """REQ-06 파일을 닫았다 다시 열어도 항목·완료 기록·이력이 그대로다."""
    item = by_key(full, "RN-2704-008")
    full.complete(item["id"], SCHED)
    before = (full.counts(), full.history(item["id"]))
    again = BoardStore(full.path)
    assert (again.counts(), again.history(item["id"])) == before
    again.close()


def test_board_with_200_items_is_fast(store):
    """REQ-12 항목 200개의 보드 목록을 0.5초 안에 만든다."""
    for n in range(200):
        store.add_item(f"항목 {n} RN-2704-{n % 100:03d}", DESK, f"2027-04-{n % 28 + 1:02d}" if n % 3 else None, DESK)
    started = time.perf_counter()
    rows = store.board(TODAY)
    elapsed = time.perf_counter() - started
    assert len(rows) == 200 and elapsed < 0.5, f"{elapsed:.3f}초"
