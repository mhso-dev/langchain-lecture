#!/usr/bin/env python3
"""Unit 12 별책 미션 · 명세 도구 (학생용 뼈대)

명세(spec.md)를 사람이 읽는 글로만 두지 않고 **기계가 검사**합니다.
문장 틀을 지켰는가, 기준 없는 말이 남았는가, 받아 적은 요구가 빠지지 않았는가, 요구사항마다 테스트가 있는가.

단계 S2(parse_spec · lint_spec)와 S7(trace_matrix)의 함수가 이 파일에 있습니다. 해설용 완성본은 ../../solution/scripts/spec_tools.py 에 있습니다.

    python scripts/spec_tools.py lint     # 명세 검사. 문제가 있으면 종료 코드 1
    python scripts/spec_tools.py trace    # 요구사항 ↔ 테스트 추적표. 테스트 없는 요구사항이 있으면 종료 코드 1
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "specs" / "SPEC-001-handover-board" / "spec.md"
RAW_PATH = ROOT.parents[1] / "data" / "requirements" / "team_requirements.md"
TESTS_DIR = ROOT / "tests"

REQ_LINE_RE = re.compile(r"^- \*\*\[(REQ-\d{2}) \| ([^\]]+)\]\*\*\s+(.*)$")
SOURCE_RE = re.compile(r"\(출처:\s*([^)]*)\)\s*$")
RAW_ID_RE = re.compile(r"(?<![A-Za-z0-9])R(\d{1,2})(?!\d)")   # "R9는"처럼 한글이 바로 붙어도 찾습니다
REQ_ID_RE = re.compile(r"REQ-\d{2}")
KEYWORDS = {"Ubiquitous": "", "When": "WHEN", "While": "WHILE", "If": "IF", "Where": "WHERE"}   # EARS 다섯 유형과 문장 첫 낱말
SHALL_RE = re.compile(r"야 (?:한다|하며|하고)|SHALL")   # …해야 한다 · 두어야 한다 · 않아야 하며 · THE SYSTEM SHALL
VAGUE_WORDS = ("빠르게", "빨리", "빨랐으면", "적절히", "적당히", "가능한 한", "쉽게", "눈에 띄게", "좋겠")
OPEN_MARK = "[NEEDS CLARIFICATION"


def raw_ids(path: Path = RAW_PATH) -> list[str]:
    """받아 적은 요구(R1~R12)의 번호. 표의 첫 칸에서 읽습니다. 제공."""
    return [m.group(1) for line in path.read_text(encoding="utf-8").splitlines() if (m := re.match(r"^\| (R\d{1,2}) \|", line))]


# ---------------------------------------------------------------------------
# S2. 명세 읽기와 검사
# ---------------------------------------------------------------------------
def parse_spec(text: str) -> dict:
    """spec.md를 읽어 구조로 바꿉니다.

    요구사항 줄:  - **[REQ-05 | If]** IF …, 시스템은 … 해야 한다. (출처: R4)
      → {"id": "REQ-05", "kind": "If", "text": "IF …, 시스템은 … 해야 한다.", "sources": ["R4"]}
      text는 끝의 "(출처: …)"를 뗀 문장, sources는 그 안의 R번호(없으면 빈 목록).
    범위 밖:     제목에 "Out of Scope"가 든 구역(다음 '#' 제목 전까지)의 글에 나온 R번호 → out_of_scope
    열린 질문:   문서 어디든 "[NEEDS CLARIFICATION"이 남아 있는 줄 수 → open_questions
    반환: {"requirements": [...], "out_of_scope": [...], "open_questions": n}
    """
    # TODO(S2): text.splitlines()를 한 줄씩 봅니다. 상태 변수 하나: 지금 'Out of Scope' 구역 안인가.
    #     OPEN_MARK가 든 줄이면 open_questions += 1
    #     '#'로 시작하는 줄(제목)이면 구역 상태를 'Out of Scope' in line 으로 바꾸고 다음 줄로
    #     구역 안이면 RAW_ID_RE.findall(line)의 숫자마다 f'R{n}'을 out_of_scope에 (중복 없이)
    #     REQ_LINE_RE.match(line)이 맞으면: 번호 = group(1), 유형 = group(2).strip(), 본문 = group(3).strip()
    #       SOURCE_RE.search(본문)이 있으면 그 괄호 안에서 RAW_ID_RE로 출처를 뽑고, text는 SOURCE_RE.sub('', 본문).strip()
    raise NotImplementedError("S2 · parse_spec 을(를) 구현하세요")


def lint_spec(spec: dict, raw: list[str]) -> list[str]:
    """명세의 문제를 코드 목록으로 돌려줍니다(문제가 없으면 빈 목록). 요구사항마다 이 순서로, 그다음 문서 전체를 봅니다.

    <ID>:DUPLICATE        같은 번호가 앞에 이미 나왔다
    <ID>:BAD_KIND         유형이 KEYWORDS에 없다 (이 경우 KEYWORD 검사는 건너뜀)
    <ID>:KEYWORD          When · While · If · Where인데 문장이 그 낱말(대문자)로 시작하지 않는다,
                          또는 Ubiquitous인데 WHEN · WHILE · IF · WHERE로 시작한다
    <ID>:NO_SHALL         문장에 의무 표현이 없다 — SHALL_RE("…야 한다" · "…야 하며" · "SHALL")로 찾는다
    <ID>:VAGUE(<낱말>)    VAGUE_WORDS의 낱말이 들어 있다(여러 개면 처음 걸린 것 하나)
    <ID>:NO_SOURCE        출처(R번호)가 없다
    OPEN_QUESTIONS(n)     [NEEDS CLARIFICATION]이 n줄 남아 있다
    UNCOVERED:<R>         raw의 번호가 어느 요구사항의 출처에도, 범위 밖에도 없다 (raw 순서대로)
    CONFLICT:<R>          같은 번호가 출처에도 있고 범위 밖에도 있다
    """
    # TODO(S2): problems 목록에 독스트링의 코드를 순서대로 담습니다. seen = set()으로 중복 번호를 봅니다.
    #   KEYWORD: 문장이 실제로 어떤 낱말로 시작하는지 구합니다 —
    #     starts = next((k for k in ('WHEN', 'WHILE', 'IF', 'WHERE') if re.match(rf'{k}\b', text)), '')
    #     starts != KEYWORDS[kind] 이면 어긋난 것입니다(Ubiquitous의 값은 빈 문자열).
    #   NO_SHALL: not SHALL_RE.search(text)      VAGUE: VAGUE_WORDS 가운데 text에 든 첫 낱말
    #   요구사항을 다 본 뒤: open_questions가 0이 아니면 f'OPEN_QUESTIONS({n})'
    #   covered = 모든 요구사항의 sources를 모은 집합. raw의 번호마다(순서대로)
    #     covered에도 out_of_scope에도 없으면 UNCOVERED, 둘 다에 있으면 CONFLICT
    raise NotImplementedError("S2 · lint_spec 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S7. 요구사항 ↔ 테스트 추적
# ---------------------------------------------------------------------------
def trace_matrix(spec: dict, tests_dir: Path = TESTS_DIR) -> dict:
    """요구사항마다 그것을 확인하는 테스트를 찾습니다.

    tests_dir의 test_*.py를 이름순으로 ast로 읽어, 이름이 test_로 시작하는 함수의 **설명 글(독스트링)** 에 적힌 REQ 번호를 모읍니다.
    반환: {"matrix": {"REQ-01": ["test_domain.py::test_…", …], …}   # 명세의 요구사항 순서, 테스트는 파일·정의 순서
           "untested": [테스트가 하나도 없는 요구사항 번호],
           "unknown":  [테스트에는 적혀 있는데 명세에 없는 번호(정렬)]}
    """
    # TODO(S7): matrix = {req['id']: [] for req in spec['requirements']}  ·  unknown = set()
    #   for path in sorted(Path(tests_dir).glob('test_*.py')):
    #       for node in ast.parse(path.read_text(encoding='utf-8')).body:   # 파일 맨 바깥의 정의만
    #           ast.FunctionDef이고 이름이 test_로 시작하면: 설명 글 = ast.get_docstring(node) or ''
    #           REQ_ID_RE.findall(설명 글)의 번호마다(한 테스트 안에서는 중복 없이, dict.fromkeys)
    #               matrix에 있으면 f'{path.name}::{node.name}'을 더하고, 없으면 unknown에
    #   untested = 테스트 목록이 빈 번호들(요구사항 순서)  ·  unknown은 sorted로
    raise NotImplementedError("S7 · trace_matrix 을(를) 구현하세요")


def main(argv: list[str]) -> int:
    """제공."""
    spec = parse_spec(SPEC_PATH.read_text(encoding="utf-8"))
    command = argv[0] if argv else ""
    if command == "lint":
        problems = lint_spec(spec, raw_ids())
        print(f"요구사항 {len(spec['requirements'])}개 · 범위 밖 {', '.join(spec['out_of_scope']) or '없음'} · 문제 {len(problems)}건")
        for p in problems:
            print(f"  - {p}")
        return 1 if problems else 0
    if command == "trace":
        trace = trace_matrix(spec)
        for rid, tests in trace["matrix"].items():
            print(f"{rid}  {len(tests)}개  {', '.join(t.split('::')[1] for t in tests) or '— 테스트 없음'}")
        if trace["unknown"]:
            print("명세에 없는 번호:", ", ".join(trace["unknown"]))
        return 1 if trace["untested"] or trace["unknown"] else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except NotImplementedError as exc:
        print(f"NOT_IMPLEMENTED — {exc}")
        raise SystemExit(2)
