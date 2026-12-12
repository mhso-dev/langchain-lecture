"""Unit 10B 별책 미션 · 자막 검수 Deep Agent — ① 규칙 계층 (해설용 완성본)

자막 표기 규정(CAP-STYLE v3)을 코드로 옮긴 부분입니다. 모델을 쓰지 않는 순수 파이썬이라 결과가 항상 같습니다.
에이전트는 이 함수들을 도구로 불러 쓰고, 판정 자체를 모델에게 맡기지 않습니다.

    S1  큐 읽기 · 한 큐 규칙     parse_cues · dump_cues · find_contacts · check_cue
    S2  겹침 · 종합 판정         find_overlaps · check_cues · blocking_cues · verdict
    S3  자동 수정안             wrap_lines · propose_fixes

단계(S1~S3)가 이 파일에 있습니다. 학생용 뼈대는 ../starter/subtitle_rules.py 에 있습니다.
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, replace
from pathlib import Path

RULES = ("LEN", "LINES", "DUR_MIN", "DUR_MAX", "OVERLAP", "FILLER", "SPEAKER", "PII")
SEVERITY = {"PII": "block", "OVERLAP": "block", "LEN": "fix", "LINES": "fix", "DUR_MIN": "fix", "DUR_MAX": "fix",
            "SPEAKER": "fix", "FILLER": "advice"}
MAX_LINE_CHARS, MAX_LINES, MIN_MS, MAX_MS = 18, 2, 1000, 7000
LINE_BREAK = " / "
FILLER_RE = re.compile(r"^(음|어|그)\.\.\.\s*")
PHONE_RE = re.compile(r"\d{2,4}-\d{3,4}-\d{4}|\d{4}-\d{4}")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
ALLOWED_CONTACTS = {"1588-0000"}  # 방송용 대표 번호
MASK = "[비공개]"
FIELDS = ("cue_id", "start_ms", "end_ms", "speaker", "text")


@dataclass(frozen=True)
class Cue:
    cue_id: str
    start_ms: int
    end_ms: int
    speaker: str
    text: str

    @property
    def lines(self) -> list[str]:
        return self.text.split(LINE_BREAK)

    @property
    def duration_ms(self) -> int:
        return self.end_ms - self.start_ms


# ---------------------------------------------------------------------------
# S1. 큐 읽기 · 한 큐만 보고 판정하는 규칙
# ---------------------------------------------------------------------------
def parse_cues(csv_text: str) -> list[Cue]:
    """CSV 글자를 Cue 목록으로. 시각은 정수(ms)로 바꾸고, 화자·내용의 앞뒤 공백은 지웁니다."""
    rows = csv.DictReader(io.StringIO(csv_text))
    return [Cue(r["cue_id"].strip(), int(r["start_ms"]), int(r["end_ms"]), r["speaker"].strip(), r["text"].strip()) for r in rows]


def load_cues(path: Path) -> list[Cue]:
    return parse_cues(Path(path).read_text(encoding="utf-8"))


def dump_cues(cues: list[Cue]) -> str:
    """Cue 목록을 원본과 같은 모양의 CSV 글자로. parse_cues(dump_cues(x)) == x 여야 합니다."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(FIELDS)
    for c in cues:
        writer.writerow([c.cue_id, c.start_ms, c.end_ms, c.speaker, c.text])
    return buf.getvalue()


def find_contacts(text: str) -> list[tuple[str, str]]:
    """자막 안의 연락처를 [("phone" | "email", 원문), …]으로. 허용된 대표 번호는 빼고 돌려줍니다."""
    found = [("email", m.group(0)) for m in EMAIL_RE.finditer(text)]
    found += [("phone", m.group(0)) for m in PHONE_RE.finditer(text) if m.group(0) not in ALLOWED_CONTACTS]
    return found


def check_cue(cue: Cue) -> list[str]:
    """한 큐가 어긴 규칙 ID 목록(RULES 순서). OVERLAP은 이웃을 봐야 하므로 여기서 보지 않습니다."""
    broken: list[str] = []
    if any(len(line) > MAX_LINE_CHARS for line in cue.lines):
        broken.append("LEN")
    if len(cue.lines) > MAX_LINES:
        broken.append("LINES")
    if cue.duration_ms < MIN_MS:
        broken.append("DUR_MIN")
    if cue.duration_ms > MAX_MS:
        broken.append("DUR_MAX")
    if FILLER_RE.match(cue.text):
        broken.append("FILLER")
    if not cue.speaker:
        broken.append("SPEAKER")
    if find_contacts(cue.text):
        broken.append("PII")
    return broken


# ---------------------------------------------------------------------------
# S2. 겹침 · 종합 판정
# ---------------------------------------------------------------------------
def find_overlaps(cues: list[Cue]) -> list[str]:
    """앞 큐의 끝이 바로 다음 큐의 시작보다 늦으면, 앞 큐의 번호를 돌려줍니다(파일 순서 기준)."""
    return [a.cue_id for a, b in zip(cues, cues[1:]) if a.end_ms > b.start_ms]


def check_cues(cues: list[Cue]) -> dict[str, list[str]]:
    """규칙 ID → 어긴 큐 번호 목록. 위반이 없는 규칙도 빈 목록으로 넣습니다(RULES 순서)."""
    result: dict[str, list[str]] = {rule: [] for rule in RULES}
    for cue in cues:
        for rule in check_cue(cue):
            result[rule].append(cue.cue_id)
    result["OVERLAP"] = find_overlaps(cues)
    return result


def blocking_cues(violations: dict[str, list[str]]) -> list[str]:
    """차단(block) 규칙을 어긴 큐 번호. 중복 없이 정렬해서 돌려줍니다."""
    return sorted({cue_id for rule, ids in violations.items() if SEVERITY[rule] == "block" for cue_id in ids})


def verdict(violations: dict[str, list[str]]) -> str:
    """block: 차단 규칙 위반이 있음 → fix: 수정 규칙 위반이 있음 → pass: 권고만 있거나 없음."""
    levels = {SEVERITY[rule] for rule, ids in violations.items() if ids}
    return "block" if "block" in levels else "fix" if "fix" in levels else "pass"


def summarize(cues: list[Cue]) -> dict:
    """도구가 돌려줄 요약(제공 함수). 큐 번호만 담고, 자막 원문은 담지 않습니다."""
    violations = check_cues(cues)
    return {"cues": len(cues), "violations": violations, "counts": {rule: len(ids) for rule, ids in violations.items()},
            "total": sum(len(ids) for ids in violations.values()), "blocking_cues": blocking_cues(violations), "verdict": verdict(violations)}


# ---------------------------------------------------------------------------
# S3. 자동 수정안
# ---------------------------------------------------------------------------
def wrap_lines(text: str, width: int = MAX_LINE_CHARS) -> list[str]:
    """띄어쓰기에서만 끊어 한 줄이 width자를 넘지 않게 나눕니다(앞에서부터 채우는 방식). 단어 하나가 더 길면 그대로 둡니다."""
    lines: list[str] = []
    for word in text.split():
        if lines and len(lines[-1]) + 1 + len(word) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def propose_fixes(cues: list[Cue], speaker_overrides: dict[str, str] | None = None) -> tuple[list[Cue], list[dict]]:
    """규칙으로 고칠 수 있는 것만 고친 새 목록과 변경 기록을 돌려줍니다. 원본 목록은 바꾸지 않습니다.

    변경 기록 한 줄: {"cue_id", "rule", "before", "after"}
    고치는 순서(큐마다): PII 가림 → FILLER 삭제 → LEN/LINES 줄 다시 나누기 → SPEAKER(사람이 준 값이 있을 때만) → DUR_MIN → DUR_MAX
    그다음 전체를 보며 OVERLAP(앞 큐의 끝을 다음 큐의 시작으로 당김).
    """
    overrides = speaker_overrides or {}
    fixed: list[Cue] = []
    changes: list[dict] = []

    def log(cue_id: str, rule: str, before: object, after: object) -> None:
        changes.append({"cue_id": cue_id, "rule": rule, "before": before, "after": after})

    for i, cue in enumerate(cues):
        text = cue.text
        if find_contacts(text):
            masked = EMAIL_RE.sub(MASK, text)
            masked = PHONE_RE.sub(lambda m: m.group(0) if m.group(0) in ALLOWED_CONTACTS else MASK, masked)
            log(cue.cue_id, "PII", "(연락처 원문 생략)", masked)  # 변경 기록에도 원문을 남기지 않습니다
            text = masked
        if FILLER_RE.match(text):
            stripped = FILLER_RE.sub("", text)
            log(cue.cue_id, "FILLER", text, stripped)
            text = stripped
        lines = text.split(LINE_BREAK)
        if len(lines) > MAX_LINES or any(len(line) > MAX_LINE_CHARS for line in lines):
            rewrapped = wrap_lines(" ".join(lines))
            if len(rewrapped) <= MAX_LINES and all(len(line) <= MAX_LINE_CHARS for line in rewrapped):
                new_text = LINE_BREAK.join(rewrapped)
                log(cue.cue_id, "LINES" if len(lines) > MAX_LINES else "LEN", text, new_text)
                text = new_text
        speaker = cue.speaker
        if not speaker and overrides.get(cue.cue_id):
            speaker = overrides[cue.cue_id]
            log(cue.cue_id, "SPEAKER", "", speaker)
        end = cue.end_ms
        next_start = cues[i + 1].start_ms if i + 1 < len(cues) else None
        if end - cue.start_ms < MIN_MS and (next_start is None or cue.start_ms + MIN_MS <= next_start):
            log(cue.cue_id, "DUR_MIN", end, cue.start_ms + MIN_MS)
            end = cue.start_ms + MIN_MS
        if end - cue.start_ms > MAX_MS:
            log(cue.cue_id, "DUR_MAX", end, cue.start_ms + MAX_MS)
            end = cue.start_ms + MAX_MS
        fixed.append(replace(cue, text=text, speaker=speaker, end_ms=end))

    for i in range(len(fixed) - 1):
        a, b = fixed[i], fixed[i + 1]
        if a.end_ms > b.start_ms and b.start_ms - a.start_ms >= MIN_MS:
            log(a.cue_id, "OVERLAP", a.end_ms, b.start_ms)
            fixed[i] = replace(a, end_ms=b.start_ms)
    return fixed, changes
