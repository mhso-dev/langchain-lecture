"""Unit 10B 별책 미션 · 자막 검수 Deep Agent — ① 규칙 계층 (학생용 뼈대)

자막 표기 규정(CAP-STYLE v3)을 코드로 옮긴 부분입니다. 모델을 쓰지 않는 순수 파이썬이라 결과가 항상 같습니다.
에이전트는 이 함수들을 도구로 불러 쓰고, 판정 자체를 모델에게 맡기지 않습니다.

    S1  큐 읽기 · 한 큐 규칙     parse_cues · dump_cues · find_contacts · check_cue
    S2  겹침 · 종합 판정         find_overlaps · check_cues · blocking_cues · verdict
    S3  자동 수정안             wrap_lines · propose_fixes

단계(S1~S3)가 이 파일에 있습니다. 해설용 완성본은 ../solution/subtitle_rules.py 에 있습니다.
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
    # TODO(S1): csv.DictReader(io.StringIO(csv_text))로 줄을 읽어 Cue를 만듭니다.
    #   start_ms · end_ms는 int로, cue_id · speaker · text는 .strip() 해서 넣습니다.
    raise NotImplementedError("S1 · parse_cues 을(를) 구현하세요")


def load_cues(path: Path) -> list[Cue]:
    return parse_cues(Path(path).read_text(encoding="utf-8"))


def dump_cues(cues: list[Cue]) -> str:
    """Cue 목록을 원본과 같은 모양의 CSV 글자로. parse_cues(dump_cues(x)) == x 여야 합니다."""
    # TODO(S1): io.StringIO()에 csv.writer(buf, lineterminator='\n')로 씁니다. 첫 줄은 FIELDS.
    #   큐마다 [cue_id, start_ms, end_ms, speaker, text] 한 줄. buf.getvalue()를 돌려줍니다.
    #   원본 파일을 읽어 그대로 다시 쓰면 글자 하나 달라지지 않아야 합니다(검사 항목).
    raise NotImplementedError("S1 · dump_cues 을(를) 구현하세요")


def find_contacts(text: str) -> list[tuple[str, str]]:
    """자막 안의 연락처를 [("phone" | "email", 원문), …]으로. 허용된 대표 번호는 빼고 돌려줍니다."""
    # TODO(S1): EMAIL_RE.finditer(text)의 결과를 ('email', 원문)으로, PHONE_RE.finditer(text)의 결과를 ('phone', 원문)으로 모읍니다.
    #   전화번호 가운데 ALLOWED_CONTACTS(방송용 대표 번호)에 든 것은 뺍니다. 메일을 먼저, 전화를 나중에 담습니다.
    raise NotImplementedError("S1 · find_contacts 을(를) 구현하세요")


def check_cue(cue: Cue) -> list[str]:
    """한 큐가 어긴 규칙 ID 목록(RULES 순서). OVERLAP은 이웃을 봐야 하므로 여기서 보지 않습니다."""
    # TODO(S1): 규정(data/policy/subtitle_style_guide.md)의 규칙을 RULES 순서대로 확인해 어긴 규칙 ID를 목록에 담습니다.
    #     LEN      cue.lines 가운데 MAX_LINE_CHARS(18)자를 넘는 줄이 있다
    #     LINES    줄 수가 MAX_LINES(2)를 넘는다
    #     DUR_MIN  cue.duration_ms < MIN_MS      DUR_MAX  cue.duration_ms > MAX_MS  (정확히 1000 · 7000은 위반이 아님)
    #     FILLER   FILLER_RE.match(cue.text) — 문장 맨 앞의 군말만
    #     SPEAKER  화자가 빈 문자열
    #     PII      find_contacts(cue.text)가 하나라도 있다
    #   OVERLAP은 이웃 큐를 봐야 하므로 여기서 보지 않습니다.
    raise NotImplementedError("S1 · check_cue 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S2. 겹침 · 종합 판정
# ---------------------------------------------------------------------------
def find_overlaps(cues: list[Cue]) -> list[str]:
    """앞 큐의 끝이 바로 다음 큐의 시작보다 늦으면, 앞 큐의 번호를 돌려줍니다(파일 순서 기준)."""
    # TODO(S2): zip(cues, cues[1:])로 이웃한 두 큐를 봅니다. 앞 큐의 end_ms가 뒤 큐의 start_ms보다 크면 앞 큐의 cue_id를 담습니다.
    #   끝과 시작이 같은 것은 겹침이 아닙니다.
    raise NotImplementedError("S2 · find_overlaps 을(를) 구현하세요")


def check_cues(cues: list[Cue]) -> dict[str, list[str]]:
    """규칙 ID → 어긴 큐 번호 목록. 위반이 없는 규칙도 빈 목록으로 넣습니다(RULES 순서)."""
    # TODO(S2): {rule: [] for rule in RULES}로 시작해(위반이 없는 규칙도 빈 목록으로 남아야 합니다)
    #   큐마다 check_cue의 결과를 해당 규칙 목록에 cue_id로 붙이고, 마지막에 result['OVERLAP'] = find_overlaps(cues)
    raise NotImplementedError("S2 · check_cues 을(를) 구현하세요")


def blocking_cues(violations: dict[str, list[str]]) -> list[str]:
    """차단(block) 규칙을 어긴 큐 번호. 중복 없이 정렬해서 돌려줍니다."""
    # TODO(S2): SEVERITY[rule] == 'block'인 규칙의 큐 번호만 모아 중복을 없애고 정렬합니다 — sorted({…})
    raise NotImplementedError("S2 · blocking_cues 을(를) 구현하세요")


def verdict(violations: dict[str, list[str]]) -> str:
    """block: 차단 규칙 위반이 있음 → fix: 수정 규칙 위반이 있음 → pass: 권고만 있거나 없음."""
    # TODO(S2): 위반이 한 건이라도 있는 규칙의 심각도만 모읍니다: {SEVERITY[rule] for rule, ids in violations.items() if ids}
    #   'block'이 있으면 'block', 없고 'fix'가 있으면 'fix', 그 밖(권고만 있거나 없음)은 'pass'
    raise NotImplementedError("S2 · verdict 을(를) 구현하세요")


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
    # TODO(S3): text.split()으로 단어를 나눠 앞에서부터 채웁니다.
    #   마지막 줄에 ' ' + 단어를 붙여도 width 이하면 붙이고, 넘으면 새 줄을 시작합니다. 단어 하나가 width보다 길어도 자르지 않습니다.
    raise NotImplementedError("S3 · wrap_lines 을(를) 구현하세요")


def propose_fixes(cues: list[Cue], speaker_overrides: dict[str, str] | None = None) -> tuple[list[Cue], list[dict]]:
    """규칙으로 고칠 수 있는 것만 고친 새 목록과 변경 기록을 돌려줍니다. 원본 목록은 바꾸지 않습니다.

    변경 기록 한 줄: {"cue_id", "rule", "before", "after"}
    고치는 순서(큐마다): PII 가림 → FILLER 삭제 → LEN/LINES 줄 다시 나누기 → SPEAKER(사람이 준 값이 있을 때만) → DUR_MIN → DUR_MAX
    그다음 전체를 보며 OVERLAP(앞 큐의 끝을 다음 큐의 시작으로 당김).
    """
    # TODO(S3): cues를 직접 고치지 않습니다. dataclasses.replace(cue, …)로 새 Cue를 만들어 fixed에 담고, 고칠 때마다
    #   changes에 {'cue_id', 'rule', 'before', 'after'}를 한 줄씩 남깁니다. 큐마다 이 순서로 봅니다:
    #     ① PII     연락처가 있으면 EMAIL_RE.sub(MASK, …) 뒤 PHONE_RE.sub(…)로 가립니다(ALLOWED_CONTACTS는 그대로).
    #               변경 기록의 before에는 원문 대신 '(연락처 원문 생략)'을 적습니다.
    #     ② FILLER  FILLER_RE.sub('', text)
    #     ③ LEN/LINES  줄을 ' '로 이어 wrap_lines로 다시 나눕니다. 결과가 2줄 이하·줄마다 18자 이하일 때만 바꿉니다.
    #               rule은 줄 수가 넘쳤으면 'LINES', 아니면 'LEN'. 줄은 LINE_BREAK(' / ')로 다시 잇습니다.
    #     ④ SPEAKER 화자가 비어 있고 speaker_overrides에 그 큐의 값이 있을 때만 채웁니다(있는 화자는 덮어쓰지 않음).
    #     ⑤ DUR_MIN 노출이 MIN_MS보다 짧으면 끝을 start_ms + MIN_MS로 — 단, 다음 큐의 시작을 넘지 않을 때만
    #     ⑥ DUR_MAX 노출이 MAX_MS보다 길면 끝을 start_ms + MAX_MS로
    #   모든 큐를 본 뒤 OVERLAP: fixed에서 이웃한 a, b가 겹치고 b.start_ms - a.start_ms >= MIN_MS면 a의 끝을 b의 시작으로 당깁니다.
    #   반환: (fixed, changes)
    raise NotImplementedError("S3 · propose_fixes 을(를) 구현하세요")
