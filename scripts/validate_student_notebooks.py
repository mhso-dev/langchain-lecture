#!/usr/bin/env python3
"""완성본 ↔ 학생용 노트북 전수 무결성·문법·TODO 규격 검증기.

사용법:
    uv run python scripts/validate_student_notebooks.py
    uv run python scripts/validate_student_notebooks.py --strict
    uv run python scripts/validate_student_notebooks.py --json
"""

from __future__ import annotations

import argparse
import ast
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
from typing import Any
import warnings

ROOT = Path(__file__).resolve().parents[1]

PAIR_ROOTS: list[tuple[str, Path, Path, str]] = [
    ("main", ROOT / "notebooks", ROOT / "notebooks-student", "unit-*/*.ipynb"),
    ("main", ROOT / "notebooks", ROOT / "notebooks-student", "appendix-c/*.ipynb"),
    ("appendix", ROOT / "appendix" / "notebooks", ROOT / "appendix" / "notebooks-student", "*.ipynb"),
]

# Unit 01의 두 Git 실습은 터미널에 직접 입력한다. 양쪽 안내서의 핵심 명령을 검사한다.
GIT_GUIDES = {
    "unit-01/12_git_basics_branch.ipynb": ("git diff --staged", "git merge --ff-only add-welcome"),
    "unit-01/13_github_pr_conflict_repro.ipynb": ("git clone", "git push -u origin add-welcome"),
}

TODO_RE = re.compile(r"#\s*TODO\b")
SELF_CHECK_RE = re.compile(
    r"\b(assert|soft_check)\b"
    r"|raise\s+(AssertionError|ValueError|RuntimeError)"
    r"|if\s+not\s+.*?:"
    r"|(?:check|verify|validate)_\w+\("
    r"|\bpretty_print\s*\("
    r"|#\s*(?:예상\s*결과|확인\s*포인트|관찰\s*포인트|확인할\s*결과)\s*:"
)
FORBIDDEN_BOILERPLATE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("no_hint_core_impl", re.compile(r"핵심\s*(?:동작|로직|코드)을?\s*직접\s*구현해\s*보세요")),
    ("no_hint_bare_todo", re.compile(r"#\s*TODO\s*:?\s*(?:여기에\s*코드를?\s*작성하세요|직접\s*구현하세요|구현하세요)\s*$", re.M)),
    ("no_hint_bare_notimpl", re.compile(r"raise\s+NotImplementedError\(\s*[\"']TODO[\"']\s*\)")),
    (
        "no_robotic_triple_comment",
        re.compile(
            r"^\s*#\s*[①②③]\s*(?:채울\s*내용|핵심\s*API/패턴|무엇을|입출력/계약|반환/계약|반환\s*(?:JSON\s*)?계약|확인\s*기준|통과\s*확인)\s*:",
            re.M,
        ),
    ),
    (
        "no_fake_locals_blank_check",
        re.compile(r"list\(locals\(\)\.items\(\)\)|_blank_targets\b|_blank_result\s*=\s*locals\(\)\.get"),
    ),
    ("no_bytecode_co_names_check", re.compile(r"\bco_names\b")),
    ("no_private_inspect_shell_check", re.compile(r"\b_inspect\.signature\(")),
]

NON_PYTHON_CELL_MAGICS = {
    "%%writefile",
    "%%file",
    "%%bash",
    "%%sh",
    "%%html",
    "%%sql",
    "%%javascript",
    "%%js",
    "%%markdown",
    "%%latex",
    "%%svg",
}


def rel(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def preprocess_ipython_cell(src: str) -> str:
    """IPython 셀/라인 매직(%%writefile, %..., !...)을 Python 3.12 컴파일 가능 형태로 안전 전처리."""
    lines = src.splitlines()
    if not lines:
        return ""
    first_stripped = lines[0].lstrip()
    if first_stripped.startswith("%%"):
        magic_cmd = first_stripped.split()[0].lower()
        if magic_cmd in NON_PYTHON_CELL_MAGICS:
            return ""
        # %%time / %%capture 등은 첫 줄만 주석 처리하고 본문 Python 문법을 검증
        lines = ["# " + lines[0], *lines[1:]]

    cleaned: list[str] = []
    for ln in lines:
        stripped = ln.lstrip()
        if stripped.startswith(("!", "%")):
            indent = ln[: len(ln) - len(stripped)]
            cleaned.append(f"{indent}pass  # ipython magic")
        else:
            cleaned.append(ln)
    return "\n".join(cleaned)


def check_python_syntax(src: str, filename: str) -> tuple[str | None, list[str]]:
    """Python 3.12 문법 및 SyntaxWarning 검사 (top-level await 허용)."""
    code = preprocess_ipython_cell(src)
    if not code.strip():
        return None, []
    warns: list[str] = []
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", SyntaxWarning)
            compile(code, filename, "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
            for item in caught:
                warns.append(f"L{item.lineno}: {item.message}")
    except SyntaxError as exc:
        return f"L{exc.lineno}: {exc.msg}", warns
    return None, warns


def load_nb_json(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("cells"), list):
            return None, "invalid nbformat structure (missing cells list)"
        return data, None
    except Exception as exc:
        return None, str(exc)


def collect_pairs() -> tuple[list[tuple[str, Path, Path]], list[dict[str, str]]]:
    pairs: list[tuple[str, Path, Path]] = []
    unpaired: list[dict[str, str]] = []

    for scope, sol_dir, stu_dir, pattern in PAIR_ROOTS:
        sol_map = {p.relative_to(sol_dir).as_posix(): p for p in sorted(sol_dir.glob(pattern))}
        stu_map = {p.relative_to(stu_dir).as_posix(): p for p in sorted(stu_dir.glob(pattern))}

        for key in sorted(sol_map.keys() - stu_map.keys()):
            unpaired.append({"scope": scope, "kind": "missing_student", "path": rel(sol_map[key])})
        for key in sorted(stu_map.keys() - sol_map.keys()):
            unpaired.append({"scope": scope, "kind": "missing_solution", "path": rel(stu_map[key])})

        for key in sorted(sol_map.keys() & stu_map.keys()):
            unit = "appendix" if scope == "appendix" else Path(key).parts[0]
            pairs.append((unit, sol_map[key], stu_map[key]))

    return pairs, unpaired


def git_guide_error(nb: dict[str, Any], required: tuple[str, ...]) -> str | None:
    cells = nb["cells"]
    if not cells or any(cell.get("cell_type") != "markdown" for cell in cells):
        return "Git 안내서는 마크다운 셀로만 구성해야 합니다."
    lines = [line.strip() for cell in cells for line in "".join(cell.get("source", [])).splitlines()]
    expected = (
        "git switch -c add-welcome", "echo Welcome >> hello.txt",
        "git add hello.txt", "git commit -m", *required,
    )
    missing = [
        cmd for cmd in expected
        if not any(line == cmd or line.startswith(cmd + " ") for line in lines)
    ]
    if missing:
        return "Git 안내서에 누락된 내용: " + ", ".join(missing)
    return None


def run_validation(min_self_check_ratio: float = 0.25) -> dict[str, Any]:
    pairs, unpaired = collect_pairs()
    guide_pairs = {
        (ROOT / "notebooks" / name, ROOT / "notebooks-student" / name): required
        for name, required in GIT_GUIDES.items()
    }

    json_errors: list[dict[str, Any]] = []
    dirty_student_cells: list[dict[str, Any]] = []
    solution_error_outputs: list[dict[str, Any]] = []
    syntax_errors: list[dict[str, Any]] = []
    syntax_warnings: list[dict[str, Any]] = []
    missing_todo_notebooks: list[str] = []
    git_guide_errors: list[dict[str, str]] = []
    boilerplate_violations: list[dict[str, Any]] = []

    total_solution_code_cells = 0
    total_student_code_cells = 0
    total_student_todos = 0
    blank_drill_notebooks = 0

    unit_stats: dict[str, dict[str, int]] = defaultdict(
        lambda: {
            "pairs": 0,
            "todos": 0,
            "todo_cells": 0,
            "self_checked_todo_cells": 0,
            "blank_drill_notebooks": 0,
        }
    )

    for unit, sol_path, stu_path in pairs:
        u = unit_stats[unit]
        u["pairs"] += 1

        # 1) 완성본 노트북 검사
        sol_nb, sol_json_err = load_nb_json(sol_path)
        if sol_json_err or sol_nb is None:
            json_errors.append({"notebook": rel(sol_path), "error": sol_json_err})
        else:
            for idx, cell in enumerate(sol_nb.get("cells", [])):
                if cell.get("cell_type") != "code":
                    continue
                total_solution_code_cells += 1
                for out in cell.get("outputs", []) or []:
                    if out.get("output_type") == "error":
                        solution_error_outputs.append(
                            {
                                "notebook": rel(sol_path),
                                "cell": idx,
                                "ename": out.get("ename", ""),
                                "evalue": str(out.get("evalue", ""))[:160],
                            }
                        )
                src = "".join(cell.get("source", []))
                syn_err, syn_warns = check_python_syntax(src, f"{rel(sol_path)}#cell-{idx}")
                if syn_err:
                    syntax_errors.append({"notebook": rel(sol_path), "cell": idx, "error": syn_err})
                for w in syn_warns:
                    syntax_warnings.append({"notebook": rel(sol_path), "cell": idx, "warning": w})

        # 2) 학생용 노트북 검사
        stu_nb, stu_json_err = load_nb_json(stu_path)
        if stu_json_err or stu_nb is None:
            json_errors.append({"notebook": rel(stu_path), "error": stu_json_err})
            continue

        cells = stu_nb.get("cells", [])
        nb_todo_count = 0
        has_blank_drill = False
        code_cells: list[tuple[int, str]] = []

        for idx, cell in enumerate(cells):
            raw_src = "".join(cell.get("source", []))
            if "백지 훈련" in raw_src:
                has_blank_drill = True
            if cell.get("cell_type") != "code":
                continue

            total_student_code_cells += 1
            code_cells.append((idx, raw_src))

            outputs = cell.get("outputs")
            exec_count = cell.get("execution_count")
            if outputs != [] or exec_count is not None:
                dirty_student_cells.append(
                    {
                        "notebook": rel(stu_path),
                        "cell": idx,
                        "outputs_len": len(outputs) if isinstance(outputs, list) else -1,
                        "execution_count": exec_count,
                    }
                )

            syn_err, syn_warns = check_python_syntax(raw_src, f"{rel(stu_path)}#cell-{idx}")
            if syn_err:
                syntax_errors.append({"notebook": rel(stu_path), "cell": idx, "error": syn_err})
            for w in syn_warns:
                syntax_warnings.append({"notebook": rel(stu_path), "cell": idx, "warning": w})

            cell_todos = len(TODO_RE.findall(raw_src))
            nb_todo_count += cell_todos

            for rule_name, pat in FORBIDDEN_BOILERPLATE_PATTERNS:
                m = pat.search(raw_src)
                if m:
                    boilerplate_violations.append(
                        {
                            "notebook": rel(stu_path),
                            "cell": idx,
                            "rule": rule_name,
                            "snippet": m.group(0)[:100],
                        }
                    )

        # TODO 코드 셀 인접 자가검증 비율 집계 (해당 셀 또는 바로 다음 코드 셀에 assert/soft_check/가드 존재)
        for ci, (cell_idx, raw_src) in enumerate(code_cells):
            if TODO_RE.search(raw_src):
                u["todo_cells"] += 1
                next_src = code_cells[ci + 1][1] if ci + 1 < len(code_cells) else ""
                if SELF_CHECK_RE.search(raw_src) or SELF_CHECK_RE.search(next_src):
                    u["self_checked_todo_cells"] += 1

        total_student_todos += nb_todo_count
        u["todos"] += nb_todo_count
        if required := guide_pairs.get((sol_path, stu_path)):
            for path, nb in ((sol_path, sol_nb), (stu_path, stu_nb)):
                if nb is not None and (error := git_guide_error(nb, required)):
                    git_guide_errors.append({"notebook": rel(path), "error": error})
        elif nb_todo_count == 0:
            missing_todo_notebooks.append(rel(stu_path))
        if has_blank_drill:
            blank_drill_notebooks += 1
            u["blank_drill_notebooks"] += 1

    total_todo_cells = sum(v["todo_cells"] for v in unit_stats.values())
    total_self_checked = sum(v["self_checked_todo_cells"] for v in unit_stats.values())
    self_check_ratio = (total_self_checked / total_todo_cells) if total_todo_cells else 0.0
    blank_drill_ratio = (blank_drill_notebooks / len(pairs)) if pairs else 0.0

    units_summary: dict[str, dict[str, Any]] = {}
    for unit_name in sorted(unit_stats):
        st = unit_stats[unit_name]
        ratio = (st["self_checked_todo_cells"] / st["todo_cells"]) if st["todo_cells"] else 0.0
        units_summary[unit_name] = {
            **st,
            "self_check_ratio": round(ratio, 4),
            "blank_drill_ratio": round(st["blank_drill_notebooks"] / max(1, st["pairs"]), 4),
        }

    errors_count = (
        len(unpaired)
        + len(json_errors)
        + len(dirty_student_cells)
        + len(solution_error_outputs)
        + len(syntax_errors)
        + len(missing_todo_notebooks)
        + len(git_guide_errors)
        + len(boilerplate_violations)
    )
    strict_failures: list[str] = []
    if syntax_warnings:
        strict_failures.append(f"SyntaxWarning {len(syntax_warnings)}건")
    if self_check_ratio < min_self_check_ratio:
        strict_failures.append(
            f"전 과정 TODO 인접 자가검증 비율 {self_check_ratio:.1%} < 하한 {min_self_check_ratio:.1%}"
        )

    return {
        "summary": {
            "pairs": len(pairs),
            "total_notebooks": len(pairs) * 2,
            "solution_code_cells": total_solution_code_cells,
            "student_code_cells": total_student_code_cells,
            "unpaired_count": len(unpaired),
            "json_error_count": len(json_errors),
            "dirty_student_cell_count": len(dirty_student_cells),
            "student_clean_ratio": round(
                1.0 - (len(dirty_student_cells) / max(1, total_student_code_cells)), 4
            ),
            "solution_error_output_count": len(solution_error_outputs),
            "syntax_error_count": len(syntax_errors),
            "syntax_warning_count": len(syntax_warnings),
            "student_todo_total": total_student_todos,
            "student_todo_cells": total_todo_cells,
            "missing_todo_notebook_count": len(missing_todo_notebooks),
            "git_guide_error_count": len(git_guide_errors),
            "boilerplate_violation_count": len(boilerplate_violations),
            "blank_drill_notebooks": blank_drill_notebooks,
            "blank_drill_ratio": round(blank_drill_ratio, 4),
            "self_checked_todo_cells": total_self_checked,
            "self_check_ratio": round(self_check_ratio, 4),
            "min_self_check_ratio_gate": min_self_check_ratio,
            "errors_count": errors_count,
            "strict_failures": strict_failures,
        },
        "units": units_summary,
        "issues": {
            "unpaired": unpaired,
            "json_errors": json_errors,
            "dirty_student_cells": dirty_student_cells,
            "solution_error_outputs": solution_error_outputs,
            "syntax_errors": syntax_errors,
            "syntax_warnings": syntax_warnings,
            "missing_todo_notebooks": missing_todo_notebooks,
            "git_guide_errors": git_guide_errors,
            "boilerplate_violations": boilerplate_violations,
        },
    }


def print_report(report: dict[str, Any]) -> None:
    s = report["summary"]
    print("=== 학생용 · 완성본 노트북 전수 검증 결과 ===")
    print(f"  1) 파일 1:1 대칭     : {s['pairs']}쌍 (총 {s['total_notebooks']}개) | 미대칭 {s['unpaired_count']}건 | JSON 오류 {s['json_error_count']}건")
    print(f"  2) 학생본 클린 상태  : 코드 셀 {s['student_code_cells']}개 중 오염 {s['dirty_student_cell_count']}건 (클린율 {s['student_clean_ratio']:.1%})")
    print(f"  3) Python 3.12 문법  : 전체 코드 셀 {s['solution_code_cells'] + s['student_code_cells']}개 | 오류 {s['syntax_error_count']}건 | SyntaxWarning {s['syntax_warning_count']}건")
    print(f"  4) 완성본 에러 출력  : {s['solution_error_output_count']}건")
    print(
        f"  5) TODO·자가검증·백지: #TODO {s['student_todo_total']}개 (필수 TODO 누락 {s['missing_todo_notebook_count']}건 · "
        f"Git 안내서 오류 {s['git_guide_error_count']}건 · "
        f"금지 보일러플레이트 {s['boilerplate_violation_count']}건) | "
        f"백지 훈련 {s['blank_drill_notebooks']}/{s['pairs']} ({s['blank_drill_ratio']:.1%}) | "
        f"인접 자가검증 {s['self_checked_todo_cells']}/{s['student_todo_cells']} ({s['self_check_ratio']:.1%}, 하한 {s['min_self_check_ratio_gate']:.0%})"
    )
    print("\n  [단원별 TODO · 인접 자가검증 · 백지 훈련 현황]")
    for unit_name, st in report["units"].items():
        print(
            f"    - {unit_name:10s}: {st['pairs']:2d}쌍 | #TODO {st['todos']:3d}개 | "
            f"자가검증 {st['self_checked_todo_cells']:3d}/{st['todo_cells']:3d} ({st['self_check_ratio']:5.1%}) | "
            f"백지 훈련 {st['blank_drill_notebooks']:2d}/{st['pairs']:2d}"
        )

    issues = report["issues"]
    for key, items in issues.items():
        if items:
            print(f"\n  ❌ {key} ({len(items)}건):")
            for item in items[:20]:
                print(f"     - {item}")
    if s["strict_failures"]:
        print("\n  ⚠️ strict 게이트 미달:")
        for msg in s["strict_failures"]:
            print(f"     - {msg}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="완성본 ↔ 학생용 노트북 전수 무결성 검증기")
    parser.add_argument("--strict", action="store_true", help="SyntaxWarning 또는 자가검증 하한 미달 시에도 Exit 1")
    parser.add_argument("--json", action="store_true", help="검증 결과를 JSON으로 출력")
    parser.add_argument(
        "--min-self-check-ratio",
        type=float,
        default=0.25,
        help="strict 모드 전 과정 TODO 인접 자가검증 비율 참고 하한 (기본 0.25 — 억지 껍데기 검증 방지)",
    )
    args = parser.parse_args(argv)

    report = run_validation(min_self_check_ratio=args.min_self_check_ratio)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_report(report)

    s = report["summary"]
    if s["errors_count"] > 0:
        return 1
    if args.strict and s["strict_failures"]:
        return 1
    if not args.json:
        print("\n✅ 전체 노트북 전수 무결성·문법·TODO 규격 검증을 통과했습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
