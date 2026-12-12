"""Unit 12 별책 미션 · 인수인계 보드 — SQLite 저장소 (해설용 완성본)

화면(app_handover_board.py)은 이 클래스와 briefing.write_brief만 부릅니다. 규칙 판단은 domain.py에 맡기고, 여기서는 **한 번만 기록되는 것**과
**지워지지 않는 것**을 데이터베이스가 보장하게 합니다.

단계 S4의 메서드가 이 파일에 있습니다. 학생용 뼈대는 ../../starter/board/store.py 에 있습니다.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Callable

from board import domain

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT NOT NULL UNIQUE,
    text TEXT NOT NULL,
    owner TEXT NOT NULL,
    due TEXT,
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'done')),
    refs TEXT NOT NULL DEFAULT '[]',
    source_note TEXT NOT NULL DEFAULT '',
    seen_count INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    done_by TEXT,
    done_at TEXT
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER,
    at TEXT NOT NULL,
    actor TEXT NOT NULL,
    action TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS notes (
    note TEXT PRIMARY KEY,
    author TEXT NOT NULL,
    receiver TEXT NOT NULL,
    imported_at TEXT NOT NULL,
    acked_by TEXT,
    acked_at TEXT
);
CREATE TABLE IF NOT EXISTS briefs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    at TEXT NOT NULL,
    by TEXT NOT NULL,
    board_sha TEXT NOT NULL,
    body TEXT NOT NULL,
    model TEXT NOT NULL,
    model_calls INTEGER NOT NULL CHECK (model_calls >= 1),
    input_tokens INTEGER NOT NULL,
    output_tokens INTEGER NOT NULL,
    latency_ms INTEGER NOT NULL
);
CREATE TRIGGER IF NOT EXISTS items_no_delete BEFORE DELETE ON items
BEGIN SELECT RAISE(ABORT, 'NO_DELETE'); END;
CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON events
BEGIN SELECT RAISE(ABORT, 'NO_DELETE'); END;
CREATE TRIGGER IF NOT EXISTS briefs_no_delete BEFORE DELETE ON briefs
BEGIN SELECT RAISE(ABORT, 'NO_DELETE'); END;
"""


class BoardError(Exception):
    """보드가 거절한 요청. code는 화면과 테스트가 읽는 짧은 이름입니다."""

    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


class BoardStore:
    def __init__(self, path: Path | str, clock: Callable[[], str] = _now, staff: dict[str, str] | None = None):
        """path의 SQLite 파일을 엽니다(없으면 만듭니다). clock은 시각 문자열을 돌려주는 함수(테스트에서 고정), staff는 {이름: 사용자 ID}. 제공."""
        self.path = str(path)
        self.clock = clock
        self.staff = staff if staff is not None else domain.load_staff()
        self.db = sqlite3.connect(self.path, isolation_level=None, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    # -- 제공 도우미 -----------------------------------------------------------
    def _event(self, item_id: int | None, actor: str, action: str, detail: str = "") -> None:
        self.db.execute("INSERT INTO events (item_id, at, actor, action, detail) VALUES (?, ?, ?, ?, ?)", (item_id, self.clock(), actor, action, detail))

    def _item(self, item_id: int) -> dict:
        row = self.db.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if row is None:
            raise BoardError("NOT_FOUND", f"item {item_id}")
        return {**dict(row), "refs": json.loads(row["refs"])}

    def _user(self, user_id: str) -> str:
        if user_id not in self.staff.values():
            raise BoardError("UNKNOWN_USER", user_id)
        return user_id

    def history(self, item_id: int) -> list[dict]:
        """항목 하나의 이력(오래된 것부터). 제공."""
        return [dict(r) for r in self.db.execute("SELECT at, actor, action, detail FROM events WHERE item_id = ? ORDER BY id", (item_id,))]

    def counts(self) -> dict:
        """{"open": n, "done": n, "events": n, "notes": n}. 제공."""
        one = lambda sql: self.db.execute(sql).fetchone()[0]  # noqa: E731
        return {"open": one("SELECT COUNT(*) FROM items WHERE status = 'open'"), "done": one("SELECT COUNT(*) FROM items WHERE status = 'done'"),
                "events": one("SELECT COUNT(*) FROM events"), "notes": one("SELECT COUNT(*) FROM notes")}

    def save_brief(self, by: str, board_sha: str, brief: dict, usage: dict) -> int:
        """검증을 통과한 인수 브리핑을 저장합니다(REQ-16). briefing.write_brief만 부릅니다. 제공.

        usage는 UsageMeter.since()의 결과입니다. **모델을 한 번도 부르지 않은 글은 브리핑으로 저장하지 않습니다**(NO_MODEL_CALL) —
        손으로 쓴 문장이나 대본의 답이 '모델이 쓴 브리핑'으로 남는 일을 저장소가 막습니다(표의 CHECK 제약도 같은 것을 지킵니다).
        """
        self._user(by)
        if int(usage.get("model_calls", 0)) < 1:
            raise BoardError("NO_MODEL_CALL", "모델을 부르지 않은 글은 브리핑으로 저장하지 않습니다")
        cur = self.db.execute("INSERT INTO briefs (at, by, board_sha, body, model, model_calls, input_tokens, output_tokens, latency_ms) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                              (self.clock(), by, board_sha, json.dumps({"headline": brief["headline"], "items": brief["items"]}, ensure_ascii=False), usage["model"],
                               usage["model_calls"], usage["input_tokens"], usage["output_tokens"], usage["latency_ms"]))
        self._event(None, by, "briefed", f"brief {cur.lastrowid} · {len(brief['items'])}건 · {usage['model']}")
        return cur.lastrowid

    def latest_brief(self) -> dict | None:
        """가장 최근에 저장된 인수 브리핑(없으면 None). 제공.

        {"id", "at", "by", "board_sha", "headline", "items", "usage": {"model", "model_calls", "input_tokens", "output_tokens", "latency_ms"}}
        """
        row = self.db.execute("SELECT * FROM briefs ORDER BY id DESC LIMIT 1").fetchone()
        if row is None:
            return None
        body = json.loads(row["body"])
        return {"id": row["id"], "at": row["at"], "by": row["by"], "board_sha": row["board_sha"], "headline": body["headline"], "items": body["items"],
                "usage": {k: row[k] for k in ("model", "model_calls", "input_tokens", "output_tokens", "latency_ms")}}

    # -----------------------------------------------------------------------
    # S4. 저장소
    # -----------------------------------------------------------------------
    def import_note(self, parsed: dict, by: str) -> dict:
        """parse_note의 결과를 보드에 올립니다(REQ-01 · REQ-02 · REQ-03).

        - 이미 가져온 글이면 아무것도 바꾸지 않고 {"already_imported": True, …}를 돌려줍니다.
        - 담당자는 글의 '받는 사람'(이름 → self.staff로 사용자 ID). 모르는 이름이면 BoardError("UNKNOWN_USER").
        - 같은 key의 항목이 이미 있으면 새로 만들지 않습니다. 열려 있으면 글·담당자·source_note를 최신으로 바꾸고
          seen_count를 1 늘려 이력에 "carried"를, 이미 완료됐으면 건드리지 않고 skipped_done으로 셉니다.
        - 없으면 새로 만들고 이력에 "created"를 남깁니다. 기한은 비워 둡니다(기한 미정).
        - 글 하나의 처리는 한 트랜잭션입니다(중간에 실패하면 아무것도 남지 않음).
        반환: {"already_imported", "created", "carried", "skipped_done"}
        """
        self._user(by)
        result = {"already_imported": False, "created": 0, "carried": 0, "skipped_done": 0}
        if self.db.execute("SELECT 1 FROM notes WHERE note = ?", (parsed["note"],)).fetchone():
            return {**result, "already_imported": True}
        if parsed["receiver"] not in self.staff:
            raise BoardError("UNKNOWN_USER", parsed["receiver"])
        owner, now = self.staff[parsed["receiver"]], self.clock()
        self.db.execute("BEGIN IMMEDIATE")
        try:
            self.db.execute("INSERT INTO notes (note, author, receiver, imported_at) VALUES (?, ?, ?, ?)", (parsed["note"], self.staff.get(parsed["author"], parsed["author"]), owner, now))
            for item in parsed["items"]:
                row = self.db.execute("SELECT id, status FROM items WHERE key = ?", (item["key"],)).fetchone()
                if row is None:
                    cur = self.db.execute("INSERT INTO items (key, text, owner, refs, source_note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                                          (item["key"], item["text"], owner, json.dumps(item["refs"]), parsed["note"], now))
                    self._event(cur.lastrowid, by, "created", parsed["note"])
                    result["created"] += 1
                elif row["status"] == "open":
                    self.db.execute("UPDATE items SET text = ?, owner = ?, refs = ?, source_note = ?, seen_count = seen_count + 1 WHERE id = ?",
                                    (item["text"], owner, json.dumps(item["refs"]), parsed["note"], row["id"]))
                    self._event(row["id"], by, "carried", parsed["note"])
                    result["carried"] += 1
                else:
                    result["skipped_done"] += 1
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        return result

    def add_item(self, text: str, owner: str, due: str | None, by: str) -> int:
        """급한 항목을 직접 올립니다(REQ-13). 기한은 없어도 됩니다. 글은 mask_pii로 가려서 저장합니다(REQ-10).

        key는 "manual-<번호>"(1부터). owner·by가 직원이 아니면 UNKNOWN_USER, due가 YYYY-MM-DD가 아니면 BAD_DATE, 글이 비면 EMPTY_TEXT.
        """
        self._user(owner)
        self._user(by)
        if not text.strip():
            raise BoardError("EMPTY_TEXT")
        due = self._date(due)
        clean = domain.mask_pii(text.strip())
        n = self.db.execute("SELECT COUNT(*) FROM items WHERE key LIKE 'manual-%'").fetchone()[0] + 1
        cur = self.db.execute("INSERT INTO items (key, text, owner, due, refs, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                              (f"manual-{n}", clean, owner, due, json.dumps(domain.find_refs(clean)), self.clock()))
        self._event(cur.lastrowid, by, "created", "manual")
        return cur.lastrowid

    @staticmethod
    def _date(due: str | None) -> str | None:
        if not due:
            return None
        try:
            return date.fromisoformat(due).isoformat()
        except ValueError:
            raise BoardError("BAD_DATE", str(due)) from None

    def set_due(self, item_id: int, due: str | None, by: str) -> None:
        """기한을 정하거나 지웁니다. 완료된 항목이면 ALREADY_DONE, 날짜 형식이 틀리면 BAD_DATE. 이력에 "due"를 남깁니다."""
        self._user(by)
        item = self._item(item_id)
        if item["status"] == "done":
            raise BoardError("ALREADY_DONE", item["key"])
        due = self._date(due)
        self.db.execute("UPDATE items SET due = ? WHERE id = ?", (due, item_id))
        self._event(item_id, by, "due", due or "기한 미정")

    def complete(self, item_id: int, by: str) -> dict:
        """항목을 완료로 바꿉니다. 담당자만 할 수 있고(REQ-05), 한 번만 기록됩니다(REQ-11).

        판단과 변경을 **한 문장**으로 합니다: UPDATE … WHERE id = ? AND status = 'open' AND owner = ?
        바뀐 행이 0이면 domain.completion_error로 이유를 찾아 이력에 "complete_denied"(detail=이유)를 남기고 BoardError를 냅니다.
        성공하면 done_by · done_at을 적고 이력에 "completed"를 남긴 뒤 항목을 돌려줍니다.
        """
        self._user(by)
        now = self.clock()
        cur = self.db.execute("UPDATE items SET status = 'done', done_by = ?, done_at = ? WHERE id = ? AND status = 'open' AND owner = ?", (by, now, item_id, by))
        if cur.rowcount == 0:
            code = domain.completion_error(self._item(item_id), by) or "NOT_OWNER"
            self._event(item_id, by, "complete_denied", code)
            raise BoardError(code, f"item {item_id}")
        self._event(item_id, by, "completed")
        return self._item(item_id)

    def ack_note(self, note: str, by: str) -> None:
        """인수인계 글을 '받았습니다'로 확인합니다(REQ-09). 받는 사람만 할 수 있습니다.

        글이 없으면 NOT_FOUND, 받는 사람이 아니면 NOT_RECEIVER, 이미 확인했으면 ALREADY_ACKED.
        """
        self._user(by)
        row = self.db.execute("SELECT receiver, acked_by FROM notes WHERE note = ?", (note,)).fetchone()
        if row is None:
            raise BoardError("NOT_FOUND", note)
        if row["receiver"] != by:
            raise BoardError("NOT_RECEIVER", note)
        if row["acked_by"]:
            raise BoardError("ALREADY_ACKED", note)
        self.db.execute("UPDATE notes SET acked_by = ?, acked_at = ? WHERE note = ?", (by, self.clock(), note))
        self._event(None, by, "acked", note)

    def board(self, today: date) -> list[dict]:
        """보드 목록. 모든 항목을 domain.sort_board 순서로, refs는 목록으로 풀어서 돌려줍니다(REQ-04 · REQ-07 · REQ-12)."""
        rows = [{**dict(r), "refs": json.loads(r["refs"])} for r in self.db.execute("SELECT * FROM items")]
        return domain.sort_board(rows, today)

    def notes(self) -> list[dict]:
        """가져온 인수인계 글 목록(이름순). 확인하지 않은 글은 acked_by가 None입니다(REQ-09)."""
        return [dict(r) for r in self.db.execute("SELECT * FROM notes ORDER BY note")]
