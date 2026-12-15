"""교재 코드·출력 분류와 노트북 미수록 경고의 회귀 검사."""

import html
import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_notebook_web_sync.py"
spec = importlib.util.spec_from_file_location("notebook_web_sync", SCRIPT)
assert spec and spec.loader
sync = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = sync
spec.loader.exec_module(sync)


def block(title, body, attrs=""):
    header = f'<div class="code-block-header"><span>{html.escape(title)}</span></div>' if title else ""
    return f"{header}<pre{attrs}><code>{html.escape(body)}</code></pre>"


def audit(tmp_path, page, *sources):
    notebook = tmp_path / "example.ipynb"
    cells = [{"cell_type": "code", "source": src, "outputs": []} for src in sources]
    notebook.write_text(json.dumps({"cells": cells}), encoding="utf-8")
    lesson = tmp_path / "lesson.html"
    lesson.write_text(page, encoding="utf-8")
    return sync.audit_page_parity(lesson, str(notebook))["issues"]


@pytest.mark.parametrize("title", ["Python · JSON 출력", "python (AWS JSON)", "Python & SQL", "Python · SQLite", "Python · .env"])
def test_python_title_keeps_both_definitions_and_references(tmp_path, title):
    page = block(title, "value = unseen // 2") + block("Python", "print(value)")
    issues = audit(tmp_path, page, "unseen = 10", "value = unseen // 2")
    assert [(i["type"], i["symbol"]) for i in issues] == [("hidden_definition", "unseen")]


@pytest.mark.parametrize("title, text", [
    ("Cypher", "// unseen()\nMATCH (n) RETURN n"),
    ("SQL / Python", "SELECT unseen FROM records"),
    ("JavaScript", "unseen()"),
    ("YAML", "name: unseen"),
    ("JSON", '{"name": "unseen"}'),
    ("Nginx", "location /unseen {}"),
    ("Output", "unseen"),
    ("실행 출력", "unseen"),
])
def test_non_python_neither_reads_nor_defines_names(tmp_path, title, text):
    page = block(title, text) + block(title, "needed = 1") + block("Python", "print(needed)")
    issues = audit(tmp_path, page, "unseen = 0", "needed = 1")
    assert [(i["type"], i["symbol"]) for i in issues] == [("hidden_definition", "needed")]


def test_headers_do_not_leak_and_output_checks_still_run(tmp_path):
    page = block("JavaScript", "other()").replace(
        'class="code-block-header"', 'class="code-block-header" data-code-role="supplement"'
    )
    page += block("", "print(missing)") + block("Python · 출력", "other", ' class="nb-output-pre"')
    page += block("", "", ' class="nb-output-pre"')
    issues = audit(tmp_path, page, "other = 1", "missing = 2", "print(missing)")
    assert [i["type"] for i in issues] == ["hidden_definition", "html_output_without_nb_output", "empty_output_block"]
    assert issues[0]["symbol"] == "missing"


def test_unlabelled_output_and_commands_do_not_count_as_python(tmp_path):
    page = '<div class="io-panel-header output">결과</div><div class="io-panel-body">'
    page += block("", "unseen") + "</div>" + block("", "uv run unseen.py")
    assert audit(tmp_path, page, "unseen = 1") == []


def lines(n):
    return "\n".join(f"value_{i} = {i}" for i in range(n))


@pytest.mark.parametrize("size, shown, severity", [
    (49, 0, None), (50, 0, "P1"), (59, 0, "P1"), (60, 8, "P0"), (60, 9, None),
    (61, 9, "P0"),  # 9/61은 표시용 반올림 전에는 15% 미만이다.
])
def test_large_cell_thresholds(tmp_path, size, shown, severity):
    issues = audit(tmp_path, block("Python · SQL", lines(shown)), lines(size))
    assert [i["severity"] for i in issues] == ([severity] if severity else [])


YAML = "services:\n" + "\n".join(f"  service_{i}: image_{i}" for i in range(48))
SOURCE = f'config = """\n{YAML}\n""".strip()\nprint(config)'


def test_exact_yaml_is_cell_local_and_does_not_define_python_names(tmp_path):
    page = block("YAML · 강사 설계 예시", YAML) + block("Python", "print(config)")
    issues = audit(tmp_path, page, SOURCE, SOURCE.replace("image_0", "changed"))
    assert [(i["type"], i.get("cell")) for i in issues] == [("omitted_large_cell", 1), ("hidden_definition", None)]
    assert issues[1]["symbol"] == "config"
    assert issues[1]["defined_in_cells"] == [0, 1]


@pytest.mark.parametrize("page", [
    block("YAML", YAML.replace("image_1", "other", 1)),
    block("YAML", YAML.replace("  service_1", "    service_1", 1)),
    block("YAML", YAML.splitlines()[0]),
    block("YAML", YAML, ' class="nb-output-pre"'),
    block("출력", YAML),
])
def test_yaml_requires_the_whole_literal(tmp_path, page):
    issues = audit(tmp_path, page, SOURCE)
    assert [i["type"] for i in issues] == ["omitted_large_cell"]


def test_short_yaml_cannot_exempt_a_long_python_cell(tmp_path):
    src = 'config = """name: sample\njobs: []"""\n' + lines(60)
    issues = audit(tmp_path, block("YAML", "name: sample\njobs: []"), src)
    assert [i["severity"] for i in issues] == ["P0"]


def test_dynamic_yaml_is_not_evaluated_or_credited(tmp_path):
    source = SOURCE.replace('""".strip()', '""".replace("image_1", "other")')
    issues = audit(tmp_path, block("YAML", YAML), source)
    assert [i["type"] for i in issues] == ["omitted_large_cell"]


@pytest.mark.parametrize("shown, expected_names", [(8, ["State", "prepare"]), (9, [])])
def test_hidden_definitions_use_python_coverage_threshold(tmp_path, shown, expected_names):
    src = lines(56) + "\nclass State:\n    pass\ndef prepare():\n    return State()"
    page = block("Python · SQLite", lines(shown)) + block("Python", "print(State, prepare())")
    issues = audit(tmp_path, page, src)
    assert [i["symbol"] for i in issues if i["type"] == "hidden_definition"] == expected_names
    assert audit(tmp_path, page + block("Python", src), src) == []
