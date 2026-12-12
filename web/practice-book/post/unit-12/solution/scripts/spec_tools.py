#!/usr/bin/env python3
"""Unit 12 별책 미션 · 명세 도구 (해설용 완성본)

명세(spec.md)를 사람이 읽는 글로만 두지 않고 **기계가 검사**합니다.
문장 틀을 지켰는가, 기준 없는 말이 남았는가, 받아 적은 요구가 빠지지 않았는가, 요구사항마다 테스트가 있는가.

단계 S2(parse_spec · lint_spec)와 S7(trace_matrix)의 함수가 이 파일에 있습니다. 학생용 뼈대는 ../../starter/scripts/spec_tools.py 에 있습니다.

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
    requirements, out_of_scope, open_questions, in_scope_section = [], [], 0, False
    for line in text.splitlines():
        if OPEN_MARK in line:
            open_questions += 1
        if line.startswith("#"):
            in_scope_section = "Out of Scope" in line
            continue
        if in_scope_section:
            out_of_scope += [f"R{n}" for n in RAW_ID_RE.findall(line) if f"R{n}" not in out_of_scope]
        m = REQ_LINE_RE.match(line)
        if m:
            body = m.group(3).strip()
            src = SOURCE_RE.search(body)
            sources = [f"R{n}" for n in RAW_ID_RE.findall(src.group(1))] if src else []
            requirements.append({"id": m.group(1), "kind": m.group(2).strip(), "text": SOURCE_RE.sub("", body).strip(), "sources": sources})
    return {"requirements": requirements, "out_of_scope": out_of_scope, "open_questions": open_questions}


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
    problems: list[str] = []
    seen: set[str] = set()
    for req in spec["requirements"]:
        rid, text = req["id"], req["text"]
        if rid in seen:
            problems.append(f"{rid}:DUPLICATE")
        seen.add(rid)
        if req["kind"] not in KEYWORDS:
            problems.append(f"{rid}:BAD_KIND")
        else:
            keyword = KEYWORDS[req["kind"]]
            starts = next((k for k in ("WHEN", "WHILE", "IF", "WHERE") if re.match(rf"{k}\b", text)), "")
            if starts != keyword:
                problems.append(f"{rid}:KEYWORD")
        if not SHALL_RE.search(text):
            problems.append(f"{rid}:NO_SHALL")
        vague = next((w for w in VAGUE_WORDS if w in text), None)
        if vague:
            problems.append(f"{rid}:VAGUE({vague})")
        if not req["sources"]:
            problems.append(f"{rid}:NO_SOURCE")
    if spec["open_questions"]:
        problems.append(f"OPEN_QUESTIONS({spec['open_questions']})")
    covered = {s for req in spec["requirements"] for s in req["sources"]}
    for rid in raw:
        if rid not in covered and rid not in spec["out_of_scope"]:
            problems.append(f"UNCOVERED:{rid}")
        if rid in covered and rid in spec["out_of_scope"]:
            problems.append(f"CONFLICT:{rid}")
    return problems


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
    matrix: dict[str, list[str]] = {req["id"]: [] for req in spec["requirements"]}
    unknown: set[str] = set()
    for path in sorted(Path(tests_dir).glob("test_*.py")):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                for rid in dict.fromkeys(REQ_ID_RE.findall(ast.get_docstring(node) or "")):
                    if rid in matrix:
                        matrix[rid].append(f"{path.name}::{node.name}")
                    else:
                        unknown.add(rid)
    return {"matrix": matrix, "untested": [rid for rid, tests in matrix.items() if not tests], "unknown": sorted(unknown)}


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
