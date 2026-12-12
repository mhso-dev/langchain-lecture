"""Unit 12 별책 미션 · 인수인계 보드 — 도메인 규칙 (해설용 완성본)

저장소도 화면도 모르는 **순수 함수**만 둡니다. 명세(specs/SPEC-001-handover-board/spec.md)의 낱말을 그대로 씁니다:
미결 항목(item) · 대표 번호(key) · 담당자(owner) · 기한(due) · 기한 미정 · 기한 지남 · 받는 사람(receiver).

단계 S3의 함수가 이 파일에 있습니다. 학생용 뼈대는 ../../starter/board/domain.py 에 있습니다.
"""

from __future__ import annotations

import csv
import os
import re
from datetime import date
from pathlib import Path

# 실습 데이터 폴더. 프로젝트를 다른 곳에 복사해 시험할 때는 환경 변수 BOARD_DATA_DIR로 알려 줍니다.
DATA_DIR = Path(os.environ.get("BOARD_DATA_DIR") or Path(__file__).resolve().parents[3] / "data")

REF_RE = re.compile(r"(?:RN-\d{4}-\d{3}|INC-\d{4}-\d{2}|CR-\d{4}-\d{2}|BS-\d{4}-\d{2})")
PHONE_RE = re.compile(r"01[016-9]-\d{3,4}-\d{4}")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
HEADER_RE = re.compile(r"작성:\s*(?P<author>[^()\s]+)\([^)]*\)\s*·\s*받는 사람:\s*(?P<receiver>[^()\s]+)\(")
MASK = "[연락처 가림]"
OPEN_HEADING = "## 미결"
DUE_ORDER = {"none": 0, "overdue": 1, "ok": 2, "done": 3}  # 보드 정렬 순서: 기한 미정 → 기한 지남 → 기한 안 → 완료


def load_staff(data_dir: Path = DATA_DIR) -> dict[str, str]:
    """운영 직원 4명의 {이름: 사용자 ID}. 제공 함수."""
    with (data_dir / "members.csv").open(encoding="utf-8", newline="") as f:
        return {row["name"]: row["user_id"] for row in csv.DictReader(f) if row["team_id"] == "STAFF"}


# ---------------------------------------------------------------------------
# S3. 도메인 규칙
# ---------------------------------------------------------------------------
def mask_pii(text: str) -> str:
    """전화번호와 메일 주소를 MASK로 바꿉니다(REQ-10). 대여 번호 같은 업무 번호는 건드리지 않습니다."""
    return PHONE_RE.sub(MASK, EMAIL_RE.sub(MASK, text))


def find_refs(text: str) -> list[str]:
    """글에 나온 업무 번호(RN- · INC- · CR- · BS-)를 나온 순서대로, 중복 없이(REQ-08)."""
    seen: list[str] = []
    for ref in REF_RE.findall(text):
        if ref not in seen:
            seen.append(ref)
    return seen


def parse_note(text: str, name: str) -> dict:
    """인수인계 글 하나에서 '## 미결' 구역의 항목을 뽑습니다(REQ-01).

    - 작성자·받는 사람은 "- 작성: 천하늘(데스크) · 받는 사람: 설태양(편성)" 줄에서 이름만.
    - '## 미결' 다음 줄부터 다음 '## ' 제목 전까지가 대상. "- "로 시작하는 줄이 항목 하나이고,
      들여 쓴 줄은 바로 앞 항목에 한 칸 띄워 이어 붙입니다.
    - 항목 글에서 굵게(**)와 백틱(`) 표시는 지우고, mask_pii로 연락처를 가립니다.
    - key(대표 번호)는 첫 번째 업무 번호. 번호가 없으면 "<글 이름>#<순번>"(순번은 1부터).
    반환: {"note", "author", "receiver", "items": [{"key", "text", "refs"}]}
    """
    header = HEADER_RE.search(text)
    lines: list[str] = []
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.strip() == OPEN_HEADING
            continue
        if not inside or not line.strip():
            continue
        if line.startswith("- "):
            lines.append(line[2:].strip())
        elif lines and line[:1] in (" ", "\t"):
            lines[-1] += " " + line.strip()
    items = []
    for n, raw in enumerate(lines, start=1):
        clean = mask_pii(raw.replace("**", "").replace("`", ""))
        refs = find_refs(clean)
        items.append({"key": refs[0] if refs else f"{name}#{n}", "text": clean, "refs": refs})
    return {"note": name, "author": header["author"] if header else "", "receiver": header["receiver"] if header else "", "items": items}


def due_state(due: str | None, status: str, today: date) -> str:
    """항목의 기한 상태: 완료면 "done", 기한이 없으면 "none"(기한 미정 · REQ-04),
    기한이 오늘보다 이전이면 "overdue"(기한 지남 · REQ-07), 그 밖은 "ok". 기한이 오늘이면 아직 지나지 않았습니다."""
    if status == "done":
        return "done"
    if not due:
        return "none"
    return "overdue" if date.fromisoformat(due) < today else "ok"


def sort_board(items: list[dict], today: date) -> list[dict]:
    """보드에 보일 순서로 정렬한 새 목록. 각 항목에 "due_state"를 붙입니다.

    순서: 기한 미정 → 기한 지남 → 기한 안 → 완료. 같은 묶음 안에서는 기한이 이른 것 먼저, 그다음 key 순.
    """
    rows = [{**item, "due_state": due_state(item.get("due"), item["status"], today)} for item in items]
    return sorted(rows, key=lambda r: (DUE_ORDER[r["due_state"]], r.get("due") or "", r["key"]))


def completion_error(item: dict, user_id: str) -> str | None:
    """이 사용자가 이 항목을 완료할 수 없는 이유. 할 수 있으면 None.

    이미 완료된 항목이면 "ALREADY_DONE"(REQ-11), 담당자가 아니면 "NOT_OWNER"(REQ-05). 둘 다면 ALREADY_DONE이 먼저입니다.
    """
    if item["status"] == "done":
        return "ALREADY_DONE"
    return None if item["owner"] == user_id else "NOT_OWNER"
