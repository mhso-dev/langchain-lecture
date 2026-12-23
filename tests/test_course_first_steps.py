"""새 수업의 첫 연습과 Unit 08 순수 LangGraph 로컬($0) 실험·TODO 자가검증을 테스트한다.

외부 모델 호출과 데이터베이스는 사용하지 않는다.
"""

import ast
import json
from pathlib import Path
import re

import pytest

ROOT = Path(__file__).resolve().parents[1]
TODO_RE = re.compile(r"#\s*TODO\b")
FORBIDDEN_SYMBOLS = (
    "RunnableLambda",
    "ChatPromptTemplate",
    "PydanticOutputParser",
    "create_agent",
    "ToolCallLimitMiddleware",
    "ModelCallLimitMiddleware",
)


def code_cells(path: Path) -> list[str]:
    notebook = json.loads(path.read_text(encoding="utf-8"))
    return ["".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"]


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
        execute(correct[:3])
        with pytest.raises(AssertionError):
            execute([student[0]])
        loop = next(node for node in ast.parse(correct[1]).body if isinstance(node, ast.For))
        second = ast.literal_eval(loop.iter)[1]
        with pytest.raises(AssertionError):
            execute([student[0].replace("code = None", f"code = {second!r}")])
        with pytest.raises(AssertionError):
            execute([correct[0], student[1], student[2]])
