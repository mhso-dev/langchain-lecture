"""Unit 12 별책 미션 · 인수 브리핑 — 실제 모델의 글을 검증해서 저장 (해설용 완성본)

SPEC-002(specs/SPEC-002-ai-brief/spec.md)의 구현입니다. 회의에서 뒤로 미뤘던 R12 "AI가 요약도 해 주면"을 새 명세로 열었습니다.

흐름:  보드의 미결 항목 → brief_payload(필요한 칸만, 가린 글만) → 실제 모델(brief_model.ask_model)
       → validate_brief(코드가 검증) → 통과한 것만 store.save_brief(모델 이름 · 토큰 · 지연과 함께 저장)

모델의 글을 **믿고 저장하지 않습니다.** 빠뜨린 항목, 지어낸 번호, 규칙에 어긋난 우선순위가 있으면 한 번만 다시 묻고,
그래도 틀리면 `BRIEF_REJECTED`로 거절하고 아무것도 저장하지 않습니다. 미리 써 둔 문장으로 대신하지도 않습니다.

단계 S9의 함수가 이 파일에 있습니다. 학생용 뼈대는 ../../starter/board/briefing.py 에 있습니다.
"""

from __future__ import annotations

import hashlib
import json
from datetime import date
from typing import Callable

from board import brief_model, domain
from board.store import BoardError, BoardStore

STATE_WORD = {"none": "기한 미정", "overdue": "기한 지남", "ok": "진행 중"}
MAX_CHARS = 120   # summary · next_action 한 칸의 최대 글자 수(모델에게는 60자 안쪽을 부탁하고, 검증은 넉넉히)


def board_sha(rows: list[dict]) -> str:
    """미결 항목들의 지문(앞 12자리). 브리핑을 만든 뒤 보드가 바뀌었는지 볼 때 씁니다. 제공."""
    core = sorted([r["key"], r["text"], r["owner"], r.get("due") or "", r["status"]] for r in rows if r["status"] == "open")
    return hashlib.sha256(json.dumps(core, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]


# ---------------------------------------------------------------------------
# S9. 인수 브리핑
# ---------------------------------------------------------------------------
def brief_payload(rows: list[dict], names: dict[str, str], today: date) -> dict:
    """모델에 보낼 것을 만듭니다(REQ-14). **열려 있는 항목만, 필요한 칸만, 가린 글만** 보냅니다.

    rows는 store.board(today)의 결과(각 항목에 due_state가 붙어 있음), names는 {사용자 ID: 이름}.
    반환: {"today": "YYYY-MM-DD", "items": [{"key", "text", "owner", "due", "state", "seen_count", "refs"}]}
      - 완료된 항목은 뺍니다. 순서는 rows 그대로(보드 순서).
      - text는 domain.mask_pii를 한 번 더 거칩니다(저장할 때 이미 가렸어도, 밖으로 나가는 문 앞에서 다시).
      - owner는 이름(names에 없으면 ID 그대로), due는 없으면 None, state는 STATE_WORD[due_state].
      - 항목 번호(id) · 완료자 · 출처 글 같은 나머지 칸은 보내지 않습니다.
    """
    items = [{"key": r["key"], "text": domain.mask_pii(r["text"]), "owner": names.get(r["owner"], r["owner"]), "due": r.get("due") or None,
              "state": STATE_WORD[r["due_state"]], "seen_count": r["seen_count"], "refs": list(r["refs"])}
             for r in rows if r["status"] == "open"]
    return {"today": today.isoformat(), "items": items}


def validate_brief(brief: dict, rows: list[dict]) -> list[str]:
    """모델이 낸 브리핑의 문제를 코드 목록으로 돌려줍니다(문제가 없으면 빈 목록 · REQ-15). rows는 보드 목록(due_state 포함).

    먼저 문서 전체:
      NO_HEADLINE            headline이 비었다
    그다음 brief["items"]를 나온 순서대로, 항목마다 이 순서로:
      UNKNOWN_KEY(<key>)     보드의 미결 항목에 없는 key (이 경우 그 항목의 나머지 검사는 건너뜀)
      DUPLICATE(<key>)       같은 key가 앞에 이미 나왔다 (나머지 검사는 건너뜀)
      EMPTY(<key>)           summary나 next_action이 비었다
      TOO_LONG(<key>)        summary나 next_action이 MAX_CHARS 글자를 넘는다
      BAD_PRIORITY(<key>)    priority가 brief_model.PRIORITIES에 없다
      OVERDUE_NOT_NOW(<key>) 기한이 지난 항목인데 priority가 "지금"이 아니다
      PII(<key>)             summary · next_action에 전화번호나 메일 주소가 있다(domain.PHONE_RE · EMAIL_RE)
      UNKNOWN_REF(<key>:<번호>)  summary · next_action에 나온 업무 번호가 보드의 미결 항목 어디에도 없다(key와 refs를 모두 모은 것)
    마지막으로:
      UNKNOWN_REF(headline:<번호>) · PII(headline)   headline에도 같은 검사
      MISSING(<key>)         보드의 미결 항목인데 브리핑에 없다(보드 순서대로)
    """
    open_rows = {r["key"]: r for r in rows if r["status"] == "open"}
    known = set(open_rows) | {ref for r in open_rows.values() for ref in r["refs"]}
    problems: list[str] = []
    headline = str(brief.get("headline") or "").strip()
    if not headline:
        problems.append("NO_HEADLINE")
    seen: set[str] = set()

    def text_problems(label: str, text: str) -> list[str]:
        found = [f"PII({label})"] if domain.PHONE_RE.search(text) or domain.EMAIL_RE.search(text) else []
        return found + [f"UNKNOWN_REF({label}:{ref})" for ref in domain.find_refs(text) if ref not in known]

    for item in brief.get("items") or []:
        key = str(item.get("key") or "")
        if key not in open_rows:
            problems.append(f"UNKNOWN_KEY({key})")
            continue
        if key in seen:
            problems.append(f"DUPLICATE({key})")
            continue
        seen.add(key)
        summary, action = str(item.get("summary") or "").strip(), str(item.get("next_action") or "").strip()
        if not summary or not action:
            problems.append(f"EMPTY({key})")
        if max(len(summary), len(action)) > MAX_CHARS:
            problems.append(f"TOO_LONG({key})")
        if item.get("priority") not in brief_model.PRIORITIES:
            problems.append(f"BAD_PRIORITY({key})")
        elif open_rows[key]["due_state"] == "overdue" and item["priority"] != "지금":
            problems.append(f"OVERDUE_NOT_NOW({key})")
        problems += text_problems(key, f"{summary} {action}")
    problems += text_problems("headline", headline)
    problems += [f"MISSING({key})" for key in open_rows if key not in seen]
    return problems


def write_brief(store: BoardStore, today: date, by: str, ask: Callable[..., dict] | None = None,
                meter: brief_model.UsageMeter | None = None) -> dict:
    """보드의 미결 항목으로 인수 브리핑을 만들어 저장합니다(REQ-14 ~ REQ-18).

    - by가 직원이 아니면 UNKNOWN_USER, 미결 항목이 없으면 NOTHING_OPEN(모델을 부르지 않음).
    - ask(payload, meter)로 브리핑을 받습니다. ask를 주지 않으면 **실제 모델**(brief_model.ask_model)입니다.
      검사기는 틀린 답을 내는 '대본'을 ask로 넣어 거절 경로만 확인합니다 — 대본의 글은 저장되지 않습니다(아래 NO_MODEL_CALL).
    - validate_brief에 문제가 있으면 **한 번만** 다시 묻습니다: ask(payload, meter, problems).
      그래도 문제가 있으면 이력에 "brief_rejected"(detail=사유)를 남기고 BoardError("BRIEF_REJECTED", 사유)를 냅니다. 저장하지 않습니다.
    - 통과하면 store.save_brief(by, board_sha(rows), brief, usage)로 저장합니다. usage는 meter.since(시작 표시) —
      다시 물었다면 두 번의 호출이 모두 들어갑니다. 모델을 한 번도 부르지 않은 글은 save_brief가 NO_MODEL_CALL로 거절합니다.
    - 보드의 항목은 읽기만 합니다. 브리핑은 상태 · 담당자 · 기한을 바꾸지 않습니다(REQ-18).
    반환: {"id", "headline", "items", "usage", "attempts"}
    """
    store._user(by)
    rows = [r for r in store.board(today) if r["status"] == "open"]
    if not rows:
        raise BoardError("NOTHING_OPEN")
    payload = brief_payload(rows, {uid: name for name, uid in store.staff.items()}, today)
    ask = ask or brief_model.ask_model
    meter = meter or brief_model.UsageMeter()
    mark, attempts = meter.mark(), 1
    brief = ask(payload, meter)
    problems = validate_brief(brief, rows)
    if problems:
        attempts = 2
        brief = ask(payload, meter, problems)
        problems = validate_brief(brief, rows)
    if problems:
        reason = ", ".join(problems)
        store._event(None, by, "brief_rejected", reason[:300])
        raise BoardError("BRIEF_REJECTED", reason)
    usage = meter.since(mark)
    brief_id = store.save_brief(by, board_sha(rows), brief, usage)
    return {"id": brief_id, "headline": brief["headline"], "items": brief["items"], "usage": usage, "attempts": attempts}
