"""학생용·완성본 노트북 실습 구조 및 레퍼런스 난이도 표준(안내형 TODO·문법·풀이 비노출)을 검증한다.

외부 모델 호출과 데이터베이스는 사용하지 않는다.
"""

import ast
import json
from pathlib import Path
import re

import pytest

ROOT = Path(__file__).resolve().parents[1]
TODO_RE = re.compile(r"#\s*TODO\b")
LEAKED_SOLUTION_RE = re.compile(r"#\s*\[강사\s*참고\s*풀이")
NON_PYTHON_CELL_MAGICS = {"%%writefile", "%%file", "%%bash", "%%sh", "%%html", "%%sql", "%%javascript", "%%js"}


def code_cells(path: Path) -> list[str]:
    notebook = json.loads(path.read_text(encoding="utf-8"))
    return ["".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"]


def compile_cell(src: str, label: str) -> None:
    lines = src.splitlines()
    if not lines:
        return
    if lines[0].lstrip().startswith("%%"):
        cmd = lines[0].lstrip().split()[0].lower()
        if cmd in NON_PYTHON_CELL_MAGICS:
            return
        lines = ["# " + lines[0], *lines[1:]]
    cleaned = []
    for ln in lines:
        stripped = ln.lstrip()
        if stripped.startswith(("!", "%")):
            indent = ln[: len(ln) - len(stripped)]
            cleaned.append(f"{indent}pass")
        else:
            cleaned.append(ln)
    code = "\n".join(cleaned)
    if code.strip():
        compile(code, label, "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)


def execute(parts: list[str]) -> dict:
    namespace: dict = {}
    for source in parts:
        exec(source, namespace)
    return namespace


def test_first_input_and_both_function_results():
    files = sorted((ROOT / "notebooks-challenge").glob("unit-*/*.ipynb"))
    assert len(files) == 63
    for challenge in files:
        path = challenge.relative_to(ROOT / "notebooks-challenge")
        correct = code_cells(ROOT / "notebooks" / path)
        student = code_cells(ROOT / "notebooks-student" / path)

        # 레퍼런스 난이도 DNA로 개편된 노트북(기계적 decide_case 산수 워밍업 제거본):
        # 본문 API에 분산된 안내형 # TODO, Python 3.12 문법 무결성, 강사 풀이 미노출을 검증한다.
        if len(correct) < 2 or "def decide_case(" not in correct[1]:
            for idx, cell in enumerate(correct):
                compile_cell(cell, f"notebooks/{path}#code-{idx}")
            for idx, cell in enumerate(student):
                compile_cell(cell, f"notebooks-student/{path}#code-{idx}")
                assert not LEAKED_SOLUTION_RE.search(cell), f"학생본 풀이 노출: {path}#code-{idx}"
            todo_count = sum(len(TODO_RE.findall(cell)) for cell in student)
            assert todo_count >= 3, f"학생본 안내형 # TODO 부족({todo_count}<3): {path}"
            assert student != correct, f"학생본과 완성본 코드가 완전히 동일함: {path}"
            continue

        # 아직 Wave 2 개편 전인 기존 워밍업 노트북 호환 검증
        execute(correct[:3])
        with pytest.raises(AssertionError):
            execute([student[0]])
        loop = next(node for node in ast.parse(correct[1]).body if isinstance(node, ast.For))
        second = ast.literal_eval(loop.iter)[1]
        with pytest.raises(AssertionError):
            execute([student[0].replace("code = None", f"code = {second!r}")])
        with pytest.raises(AssertionError):
            execute([correct[0], student[1], student[2]])
