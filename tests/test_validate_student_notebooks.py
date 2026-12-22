"""Git 명령 안내서 두 쌍에만 학생용 코드 TODO 대신 내용 검사를 적용한다."""

import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_student_notebooks.py"
spec = importlib.util.spec_from_file_location("validate_student_notebooks", SCRIPT)
assert spec and spec.loader
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

LOCAL = "unit-01/12_git_basics_branch.ipynb"
REMOTE = "unit-01/13_github_pr_conflict_repro.ipynb"
EDIT = """git switch -c add-welcome
echo Welcome >> hello.txt
git add hello.txt
git diff --staged
git commit -m "Welcome 추가"
"""
GUIDES = {
    LOCAL: f"# Git 기록\n```bash\n{EDIT}git switch main\ngit merge --ff-only add-welcome\n```",
    REMOTE: f"# Fork부터 승인까지\n```bash\ngit clone example\n{EDIT}git push -u origin add-welcome\n```",
}


@pytest.fixture
def pair(tmp_path, monkeypatch):
    solution = tmp_path / "notebooks"
    student = tmp_path / "notebooks-student"
    monkeypatch.setattr(validator, "ROOT", tmp_path)
    monkeypatch.setattr(validator, "PAIR_ROOTS", [("main", solution, student, "unit-*/*.ipynb")])

    def write(name, source):
        files = []
        for directory in (solution, student):
            path = directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            cells = [{"cell_type": "markdown", "source": source.splitlines(keepends=True)}]
            path.write_text(json.dumps({"cells": cells}), encoding="utf-8")
            files.append(path)
        return files

    return write


@pytest.mark.parametrize("name", [LOCAL, REMOTE])
def test_markdown_guides_pass_without_todos(pair, name):
    pair(name, GUIDES[name])
    summary = validator.run_validation()["summary"]
    assert summary["pairs"] == 1
    assert summary["errors_count"] == 0
    assert summary["student_todo_total"] == 0


@pytest.mark.parametrize("side", [0, 1])
@pytest.mark.parametrize("bad_cells", [
    [],
    [{"cell_type": "markdown", "source": " "}],
    [{"cell_type": "markdown", "source": "hello.txt Git 안내서"}],
    [{"cell_type": "markdown", "source": GUIDES[LOCAL].replace("\n", " ")}],
    [{"cell_type": "markdown", "source": GUIDES[REMOTE]}],
    [{"cell_type": "raw", "source": GUIDES[LOCAL]}],
    [{"cell_type": "markdown", "source": GUIDES[LOCAL]},
     {"cell_type": "code", "source": "# TODO: 예제", "outputs": []}],
])
def test_both_sides_must_be_the_correct_markdown_guide(pair, side, bad_cells):
    path = pair(LOCAL, GUIDES[LOCAL])[side]
    path.write_text(json.dumps({"cells": bad_cells}), encoding="utf-8")
    report = validator.run_validation()
    assert report["summary"]["errors_count"] == 1
    assert report["issues"]["git_guide_errors"][0]["notebook"] == validator.rel(path)


def test_wrong_pair_and_other_unit_do_not_bypass_todo_check(pair):
    pair(REMOTE, GUIDES[LOCAL])
    pair(LOCAL.replace("unit-01", "unit-02"), GUIDES[LOCAL])
    report = validator.run_validation()
    assert report["summary"]["git_guide_error_count"] == 2
    assert report["issues"]["missing_todo_notebooks"] == ["notebooks-student/unit-02/12_git_basics_branch.ipynb"]


def test_missing_guide_still_fails_pairing(pair):
    solution, student = pair(REMOTE, GUIDES[REMOTE])
    student.unlink()
    assert validator.run_validation()["issues"]["unpaired"] == [
        {"scope": "main", "kind": "missing_student", "path": validator.rel(solution)}
    ]


@pytest.mark.parametrize("side", [0, 1])
def test_empty_file_still_fails_json_check(pair, side):
    path = pair(REMOTE, GUIDES[REMOTE])[side]
    path.write_text("", encoding="utf-8")
    assert validator.run_validation()["summary"]["json_error_count"] == 1
