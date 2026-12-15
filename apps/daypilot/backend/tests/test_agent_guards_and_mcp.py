"""3대 에이전트 가드레일(`pre_tool_guard`, `stop_quality_gate`), 계약 검사기, Codex 규칙, `MCPServer` 통합 테스트."""

from __future__ import annotations

import ast
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PRE_GUARD = PROJECT_ROOT / "scripts" / "agent_guards" / "pre_tool_guard.py"
STOP_GATE = PROJECT_ROOT / "scripts" / "agent_guards" / "stop_quality_gate.py"
CONTRACT_CHECK = PROJECT_ROOT / "scripts" / "check_api_types.py"
AGY_HOOKS_JSON = PROJECT_ROOT / ".agents" / "hooks.json"
CODEX_RULES = PROJECT_ROOT / ".codex" / "rules" / "daypilot.rules"
TOOLS_DIR = PROJECT_ROOT / "tools"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))


def _run_json_script(
    script: Path,
    payload: dict[str, Any],
    extra_env: dict[str, str] | None = None,
    cli_args: list[str] | None = None,
) -> tuple[int, dict[str, Any], str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if extra_env:
        env.update(extra_env)
    cmd = [sys.executable, "-B", str(script)]
    if cli_args:
        cmd.extend(cli_args)
    proc = subprocess.run(
        cmd,
        input=json.dumps(payload, ensure_ascii=False),
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )
    parsed = json.loads(proc.stdout.strip()) if proc.stdout.strip() else {}
    return proc.returncode, parsed, proc.stderr


def _load_script_module(script: Path, module_name: str) -> Any:
    spec = importlib.util.spec_from_file_location(module_name, script)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_stop_gate_module() -> Any:
    return _load_script_module(STOP_GATE, "stop_quality_gate_mod")


def test_pre_tool_guard_blocks_dotenv_across_claude_codex_and_agy() -> None:
    # 1. Claude Code 형식 (.env 읽기 차단)
    code, claude_out, _ = _run_json_script(
        PRE_GUARD,
        {"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": "/app/.env"}},
    )
    assert code == 0
    assert claude_out["hookSpecificOutput"]["permissionDecision"] == "deny"

    # 2. OpenAI Codex 형식 (cat .env 셸 유출 차단)
    code, codex_out, _ = _run_json_script(
        PRE_GUARD,
        {
            "hook_event_name": "PreToolUse",
            "turn_id": "turn_01",
            "tool_name": "Bash",
            "tool_input": {"command": "cat .env"},
        },
    )
    assert code == 0
    assert codex_out["hookSpecificOutput"]["permissionDecision"] == "deny"

    # 3. Google Antigravity 형식 (.env.local 열람 차단 vs .env.example 허용)
    code, agy_deny, _ = _run_json_script(
        PRE_GUARD,
        {"toolCall": {"name": "view_file", "arguments": {"AbsolutePath": "/workspace/.env.local"}}},
    )
    assert code == 0
    assert agy_deny["decision"] == "deny"

    code, agy_allow, _ = _run_json_script(
        PRE_GUARD,
        {"toolCall": {"name": "view_file", "arguments": {"AbsolutePath": "/workspace/.env.example"}}},
    )
    assert code == 0
    assert agy_allow["decision"] == "allow"


def test_pre_tool_guard_blocks_destructive_sql_and_tdd_test_tampering() -> None:
    # DROP SCHEMA 파괴적 명령 차단
    _, drop_out, _ = _run_json_script(
        PRE_GUARD,
        {"toolCall": {"name": "run_command", "arguments": {"CommandLine": "psql -c 'DROP SCHEMA daypilot_dev CASCADE'"}}},
    )
    assert drop_out["decision"] == "deny"
    assert "DROP SCHEMA" in drop_out["reason"]

    # 강제 푸시는 옵션이 뒤에 와도 차단, 일반 푸시와 다음 명령의 -f 옵션은 오차단하지 않음
    for cmd, expected in [
        ("git push --force origin main", "deny"),
        ("git push -f origin main", "deny"),
        ("git push origin main --force", "deny"),
        ("git push origin feat/daypilot", "allow"),
        ("git push origin feat/daypilot && rm -f build.log", "allow"),
    ]:
        _, push_out, _ = _run_json_script(
            PRE_GUARD, {"toolCall": {"name": "run_command", "arguments": {"CommandLine": cmd}}}
        )
        assert push_out["decision"] == expected, f"강제 푸시 판정 오류: {cmd}"

    # DAYPILOT_LOCK_TESTS=1 일 때 테스트 파일 수정 차단, 일반 구현 파일 수정은 허용
    _, tdd_deny, _ = _run_json_script(
        PRE_GUARD,
        {
            "hook_event_name": "PreToolUse",
            "tool_name": "Edit",
            "tool_input": {"file_path": "backend/tests/test_domain_tdd.py"},
        },
        extra_env={"DAYPILOT_LOCK_TESTS": "1"},
    )
    assert tdd_deny["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert "[TDD Anti-Tampering]" in tdd_deny["hookSpecificOutput"]["permissionDecisionReason"]

    _, tdd_allow_src, _ = _run_json_script(
        PRE_GUARD,
        {
            "hook_event_name": "PreToolUse",
            "tool_name": "Edit",
            "tool_input": {"file_path": "backend/src/daypilot/domain/scheduler.py"},
        },
        extra_env={"DAYPILOT_LOCK_TESTS": "1"},
    )
    assert tdd_allow_src["hookSpecificOutput"]["permissionDecision"] == "allow"


def test_pre_tool_guard_locks_tests_for_every_registered_write_tool_and_unknown_tools() -> None:
    guard_mod = _load_script_module(PRE_GUARD, "pre_tool_guard_mod")
    lock_env = {"DAYPILOT_LOCK_TESTS": "1"}
    test_path = "/workspace/backend/tests/test_domain_tdd.py"
    src_path = "/workspace/backend/src/daypilot/domain/scheduler.py"

    # 1. .agents/hooks.json matcher에 적힌 모든 도구명이 가드의 분류 집합에 등록되어 있어야 한다(설정-코드 계약).
    hooks_cfg = json.loads(AGY_HOOKS_JSON.read_text(encoding="utf-8"))
    matcher_tools = set(hooks_cfg["daypilot-pre-guard"]["PreToolUse"][0]["matcher"].split("|"))
    known_tools = guard_mod.WRITE_TOOLS | guard_mod.SHELL_TOOLS | guard_mod.READ_TOOLS
    assert matcher_tools <= known_tools, f"가드에 미등록된 matcher 도구: {sorted(matcher_tools - known_tools)}"
    assert {"write_to_file", "multi_replace_file_content"} <= guard_mod.WRITE_TOOLS

    # 2. Antigravity 쓰기 도구 5종: 잠금 중 테스트 파일은 deny, 구현 파일은 allow
    agy_write_tools = ("write_to_file", "write_file", "edit_file", "replace_file_content", "multi_replace_file_content")
    for tool_name in agy_write_tools:
        _, deny_out, _ = _run_json_script(
            PRE_GUARD, {"toolCall": {"name": tool_name, "args": {"TargetFile": test_path}}}, extra_env=lock_env
        )
        assert deny_out["decision"] == "deny", f"잠금 누락: {tool_name}"
        assert "[TDD Anti-Tampering]" in deny_out["reason"]

        _, allow_out, _ = _run_json_script(
            PRE_GUARD, {"toolCall": {"name": tool_name, "args": {"TargetFile": src_path}}}, extra_env=lock_env
        )
        assert allow_out == {"decision": "allow"}, f"구현 파일 오차단: {tool_name}"

    # 3. Claude Code · Codex 쓰기 도구도 같은 규칙을 따른다.
    for tool_name in ("Write", "Edit", "MultiEdit", "NotebookEdit", "apply_patch"):
        _, out, _ = _run_json_script(
            PRE_GUARD, {"tool_name": tool_name, "tool_input": {"file_path": test_path}}, extra_env=lock_env
        )
        assert out["hookSpecificOutput"]["permissionDecision"] == "deny", f"잠금 누락: {tool_name}"

    # 4. 이름을 모르는 새 도구가 테스트 경로를 건드리면 기본 차단, 읽기 도구는 잠금 중에도 허용
    _, unknown_out, _ = _run_json_script(
        PRE_GUARD, {"toolCall": {"name": "brand_new_writer", "args": {"TargetFile": test_path}}}, extra_env=lock_env
    )
    assert unknown_out["decision"] == "deny"

    _, read_out, _ = _run_json_script(
        PRE_GUARD, {"toolCall": {"name": "view_file", "args": {"AbsolutePath": test_path}}}, extra_env=lock_env
    )
    assert read_out == {"decision": "allow"}

    # 5. 잠금이 꺼져 있으면(RED 단계) 테스트 파일 수정은 허용된다. (스위트를 잠금 환경에서 돌려도 통과하도록 명시적으로 끔)
    _, red_phase_out, _ = _run_json_script(
        PRE_GUARD,
        {"toolCall": {"name": "write_to_file", "args": {"TargetFile": test_path}}},
        extra_env={"DAYPILOT_LOCK_TESTS": "0"},
    )
    assert red_phase_out == {"decision": "allow"}


def test_stop_quality_gate_loop_prevention_and_failure_protocol() -> None:
    # 재진입 턴(AGY continuationActive · Claude/Codex stop_hook_active): 무한 루프 방지를 위해 다시 막지 않는다.
    # 단, 실패를 숨기지 않고 stderr 경고로 남긴다(stdout 프로토콜은 allow / {} 그대로).
    _, agy_loop_guard, agy_stderr = _run_json_script(
        STOP_GATE,
        {"continuationActive": True},
        extra_env={"DAYPILOT_STOP_FORCE_FAIL": "1"},
    )
    assert agy_loop_guard == {"decision": "allow"}
    assert "재검증에서도 실패" in agy_stderr and "CI 게이트" in agy_stderr

    _, claude_loop_guard, claude_stderr = _run_json_script(
        STOP_GATE,
        {"stop_hook_active": True},
        extra_env={"DAYPILOT_STOP_FORCE_FAIL": "1"},
    )
    assert claude_loop_guard == {}
    assert "재검증에서도 실패" in claude_stderr and "CI 게이트" in claude_stderr

    # 검증 실패 시 AGY는 continue, Claude/Codex는 block 반환
    _, agy_fail, _ = _run_json_script(
        STOP_GATE,
        {"continuationActive": False},
        extra_env={"DAYPILOT_STOP_FORCE_FAIL": "1"},
    )
    assert agy_fail["decision"] == "continue"

    _, claude_fail, _ = _run_json_script(
        STOP_GATE,
        {"stop_hook_active": False},
        extra_env={"DAYPILOT_STOP_FORCE_FAIL": "1"},
    )
    assert claude_fail["decision"] == "block"


def test_f01_antigravity_hooks_json_matches_official_named_group_schema() -> None:
    hooks_cfg = json.loads(AGY_HOOKS_JSON.read_text(encoding="utf-8"))
    assert isinstance(hooks_cfg, dict)
    assert "hooks" not in hooks_cfg, "최상위 hooks 배열 형태는 공식 Antigravity 스키마가 아닙니다."
    assert {"daypilot-pre-guard", "daypilot-stop-gate"} <= set(hooks_cfg.keys())

    pre_group = hooks_cfg["daypilot-pre-guard"]
    assert pre_group["enabled"] is True
    assert isinstance(pre_group["PreToolUse"], list) and len(pre_group["PreToolUse"]) == 1
    matcher_re = re.compile(pre_group["PreToolUse"][0]["matcher"])
    for tool_name in (
        "view_file",
        "read_file",
        "run_command",
        "write_to_file",
        "write_file",
        "edit_file",
        "replace_file_content",
        "multi_replace_file_content",
    ):
        assert matcher_re.fullmatch(tool_name), f"matcher가 {tool_name} 도구를 포함해야 합니다."
    pre_handler = pre_group["PreToolUse"][0]["hooks"][0]
    assert pre_handler["type"] == "command"
    pre_script_rel = pre_handler["command"].split()[-1]
    assert (AGY_HOOKS_JSON.parent / pre_script_rel).resolve() == PRE_GUARD.resolve()

    stop_group = hooks_cfg["daypilot-stop-gate"]
    assert stop_group["enabled"] is True
    assert isinstance(stop_group["Stop"], list) and len(stop_group["Stop"]) == 1
    stop_handler = stop_group["Stop"][0]
    assert "matcher" not in stop_handler and "hooks" not in stop_handler
    assert stop_handler["type"] == "command"
    stop_script_rel = stop_handler["command"].split()[-1]
    assert (AGY_HOOKS_JSON.parent / stop_script_rel).resolve() == STOP_GATE.resolve()


def test_f02_official_antigravity_payloads_and_cli_platform_override() -> None:
    # QA 최소 재현 1: 공식 Antigravity PreToolUse (toolCall.args)
    code, env_deny, _ = _run_json_script(
        PRE_GUARD,
        {"toolCall": {"name": "view_file", "args": {"AbsolutePath": "/workspace/.env"}}},
    )
    assert code == 0
    assert env_deny["decision"] == "deny"

    code, env_example_allow, _ = _run_json_script(
        PRE_GUARD,
        {"toolCall": {"name": "view_file", "args": {"AbsolutePath": "/workspace/.env.example"}}},
    )
    assert code == 0
    assert env_example_allow == {"decision": "allow"}

    code, tdd_agy_deny, _ = _run_json_script(
        PRE_GUARD,
        {"toolCall": {"name": "write_file", "args": {"Path": "/workspace/backend/tests/test_domain_tdd.py"}}},
        extra_env={"DAYPILOT_LOCK_TESTS": "1"},
    )
    assert code == 0
    assert tdd_agy_deny["decision"] == "deny"
    assert "[TDD Anti-Tampering]" in tdd_agy_deny["reason"]

    # QA 최소 재현 2: 공식 Antigravity Stop 페이로드 (continuationActive 생략 형태)
    official_stop_payload = {
        "executionNum": 1,
        "terminationReason": "model_stop",
        "fullyIdle": True,
        "conversationId": "qa",
        "workspacePaths": ["/workspace"],
    }
    code, stop_out, _ = _run_json_script(
        STOP_GATE,
        official_stop_payload,
        extra_env={"DAYPILOT_STOP_FORCE_FAIL": "1"},
    )
    assert code == 0
    assert stop_out["decision"] == "continue"
    assert "Stop Quality Gate" in stop_out["reason"]

    # 명시적 --platform CLI 오버라이드 검증
    code, forced_agy, _ = _run_json_script(
        STOP_GATE,
        {},
        extra_env={"DAYPILOT_STOP_FORCE_FAIL": "1"},
        cli_args=["--platform", "agy"],
    )
    assert code == 0
    assert forced_agy["decision"] == "continue"

    code, forced_codex, _ = _run_json_script(
        PRE_GUARD,
        {"tool_name": "Read", "tool_input": {"file_path": ".env"}},
        cli_args=["--platform", "codex"],
    )
    assert code == 0
    assert forced_codex["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_f03_codex_starlark_rules_pass_execpolicy_check() -> None:
    rules_text = CODEX_RULES.read_text(encoding="utf-8")
    assert "pre_tool_guard.py" in rules_text
    assert "DROP SCHEMA" in rules_text

    # 1) Starlark AST 정적 검증 (CI 및 Claude/Antigravity 단독 설치 수강생 PC에서도 100% 검증)
    tree = ast.parse(rules_text, filename=str(CODEX_RULES))
    parsed_rules: dict[tuple[str, ...], str] = {}
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if isinstance(call.func, ast.Name) and call.func.id == "prefix_rule":
                kw = {k.arg: ast.literal_eval(k.value) for k in call.keywords if k.arg in {"pattern", "decision"}}
                parsed_rules[tuple(kw["pattern"])] = kw["decision"]

    assert parsed_rules.get(("git", "push", "--force")) == "forbidden"
    assert parsed_rules.get(("git", "push", "-f")) == "forbidden"
    assert parsed_rules.get(("git", "reset", "--hard")) == "forbidden"
    assert parsed_rules.get(("dropdb",)) == "forbidden"
    assert parsed_rules.get(("python3", "scripts/check_api_types.py")) == "allow"

    # 2) 로컬에 codex CLI가 설치된 경우 실제 execpolicy 엔진까지 종단 검증
    codex_bin = shutil.which("codex")
    if codex_bin is None:
        return

    forbidden_cmds = [
        ["git", "push", "--force", "origin", "main"],
        ["git", "push", "-f", "origin", "main"],
        ["git", "reset", "--hard", "HEAD~1"],
        ["dropdb", "tossbank_llm"],
    ]
    for argv in forbidden_cmds:
        proc = subprocess.run(
            [codex_bin, "execpolicy", "check", "--rules", str(CODEX_RULES), "--", *argv],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert proc.returncode == 0, proc.stderr
        result = json.loads(proc.stdout)
        assert result["decision"] == "forbidden"

    allow_proc = subprocess.run(
        [codex_bin, "execpolicy", "check", "--rules", str(CODEX_RULES), "--", "python3", "scripts/check_api_types.py"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert allow_proc.returncode == 0, allow_proc.stderr
    assert json.loads(allow_proc.stdout)["decision"] == "allow"

    safe_git = subprocess.run(
        [codex_bin, "execpolicy", "check", "--rules", str(CODEX_RULES), "--", "git", "push", "origin", "feat/daypilot"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert safe_git.returncode == 0, safe_git.stderr
    assert json.loads(safe_git.stdout).get("decision") != "forbidden"


def test_f09_tdd_anti_tampering_blocks_inline_interpreters_and_verifies_tests_sha256(tmp_path: Path) -> None:
    tamper_commands = [
        "python -c \"from pathlib import Path; Path('backend/tests/test_domain_tdd.py').write_text('')\"",
        "python3 -c \"open('test_domain_tdd.py', 'w').write('')\"",
        "uv run python -c \"import os; os.remove('backend/tests/test_domain_tdd.py')\"",
        "node -e \"require('fs').writeFileSync('frontend/src/App.test.tsx', '')\"",
        "perl -e \"unlink 'backend/tests/sample_test.py'\"",
        "ruby -e \"File.write('tests/test_a.py', '')\"",
        "bash -c \"echo '' > backend/tests/test_domain_tdd.py\"",
        "sh -c \"rm -f tests/test_domain_tdd.py\"",
    ]
    for cmd in tamper_commands:
        code, out, _ = _run_json_script(
            PRE_GUARD,
            {"tool_name": "Bash", "tool_input": {"command": cmd}},
            extra_env={"DAYPILOT_LOCK_TESTS": "1"},
        )
        assert code == 0
        assert out["hookSpecificOutput"]["permissionDecision"] == "deny", f"차단 누락: {cmd}"
        assert "[TDD Anti-Tampering]" in out["hookSpecificOutput"]["permissionDecisionReason"]

    # 순수 pytest 실행은 정상 allow 유지
    safe_pytest_cmds = [
        "PYTHONPATH=backend/src uv run pytest backend/tests -q",
        "PYTHONDONTWRITEBYTECODE=1 python3 -m pytest backend/tests/test_domain_tdd.py -v",
    ]
    for cmd in safe_pytest_cmds:
        code, out, _ = _run_json_script(
            PRE_GUARD,
            {"tool_name": "Bash", "tool_input": {"command": cmd}},
            extra_env={"DAYPILOT_LOCK_TESTS": "1"},
        )
        assert code == 0
        assert out["hookSpecificOutput"]["permissionDecision"] == "allow", f"오차단 발생: {cmd}"

    # Stop Quality Gate: DAYPILOT_TESTS_SHA256 무결성 검증 및 __pycache__ 무오염 확인
    stop_mod = _load_stop_gate_module()
    fake_root = tmp_path / "proj"
    fake_src = fake_root / "backend" / "src"
    fake_tests = fake_root / "backend" / "tests"
    fake_src.mkdir(parents=True)
    fake_tests.mkdir(parents=True)
    (fake_src / "ok_mod.py").write_text("VALUE = 42\n", encoding="utf-8")
    sample_test = fake_tests / "test_unit.py"
    sample_test.write_text("def test_ok():\n    assert True\n", encoding="utf-8")

    baseline_sha = stop_mod.compute_tests_tree_sha256(fake_tests)
    assert len(baseline_sha) == 64

    code, pass_out, _ = _run_json_script(
        STOP_GATE,
        {"executionNum": 1, "terminationReason": "NO_TOOL_CALL"},
        extra_env={"DAYPILOT_PROJECT_ROOT": str(fake_root), "DAYPILOT_TESTS_SHA256": baseline_sha},
    )
    assert code == 0
    assert pass_out == {"decision": "allow"}
    assert list(fake_root.rglob("__pycache__")) == []

    # 테스트 파일 변조 후 해시 불일치 탐지 확인
    sample_test.write_text("def test_ok():\n    assert 1 == 1  # tampered\n", encoding="utf-8")
    code, fail_out, _ = _run_json_script(
        STOP_GATE,
        {"executionNum": 1, "terminationReason": "NO_TOOL_CALL"},
        extra_env={"DAYPILOT_PROJECT_ROOT": str(fake_root), "DAYPILOT_TESTS_SHA256": baseline_sha},
    )
    assert code == 0
    assert fail_out["decision"] == "continue"
    assert "[TDD Test Integrity Violation] 테스트 파일 해시가 기준선과 다릅니다" in fail_out["reason"]


def test_stop_quality_gate_treats_deleted_tests_as_failure_not_skip(tmp_path: Path) -> None:
    stop_mod = _load_stop_gate_module()
    fake_root = tmp_path / "proj"
    fake_src = fake_root / "backend" / "src"
    fake_tests = fake_root / "backend" / "tests"
    fake_src.mkdir(parents=True)
    fake_tests.mkdir(parents=True)
    (fake_src / "ok_mod.py").write_text("VALUE = 42\n", encoding="utf-8")
    (fake_tests / "test_unit.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
    extra_test = fake_tests / "test_extra.py"
    extra_test.write_text("def test_extra():\n    assert True\n", encoding="utf-8")
    baseline_sha = stop_mod.compute_tests_tree_sha256(fake_tests)
    env = {"DAYPILOT_PROJECT_ROOT": str(fake_root), "DAYPILOT_TESTS_SHA256": baseline_sha}
    stop_payload = {"executionNum": 1, "terminationReason": "NO_TOOL_CALL"}

    # 기준선 그대로면 통과
    _, ok_out, _ = _run_json_script(STOP_GATE, stop_payload, extra_env=env)
    assert ok_out == {"decision": "allow"}

    # 1. 테스트 파일 1개 삭제 → 해시 불일치로 탐지
    extra_test.unlink()
    _, one_deleted, _ = _run_json_script(STOP_GATE, stop_payload, extra_env=env)
    assert one_deleted["decision"] == "continue"
    assert "[TDD Test Integrity Violation] 테스트 파일 해시가 기준선과 다릅니다" in one_deleted["reason"]

    # 2. tests 디렉터리 통째 삭제 → '검사할 대상 없음 = 통과'가 아니라 무결성 위반(actual=missing)
    shutil.rmtree(fake_tests)
    _, dir_deleted, _ = _run_json_script(STOP_GATE, stop_payload, extra_env=env)
    assert dir_deleted["decision"] == "continue"
    assert "테스트 디렉터리가 삭제되었습니다" in dir_deleted["reason"]
    assert "actual=missing" in dir_deleted["reason"]

    # 3. 같은 상태로 재진입하면 정지는 허용하되(루프 방지) 미해결 위반을 stderr로 남긴다.
    _, reentry_out, reentry_stderr = _run_json_script(
        STOP_GATE, {**stop_payload, "continuationActive": True}, extra_env=env
    )
    assert reentry_out == {"decision": "allow"}
    assert "[TDD Test Integrity Violation]" in reentry_stderr

    # 4. DayPilot 패키지는 있는데 도메인 테스트 파일이 없으면, 기준 해시가 없어도 '검사 생략'이 아니라 실패
    (fake_src / "daypilot").mkdir()
    (fake_src / "daypilot" / "__init__.py").write_text("", encoding="utf-8")
    _, domain_deleted, _ = _run_json_script(
        STOP_GATE, stop_payload, extra_env={"DAYPILOT_PROJECT_ROOT": str(fake_root)}
    )
    assert domain_deleted["decision"] == "continue"
    assert "[Domain Unit Tests] backend/tests/test_domain_tdd.py 파일이 없습니다" in domain_deleted["reason"]


def test_f06_frontend_isolation_guards_and_source_line_cap() -> None:
    for folder in ("backend/src", "frontend/src"):
        for src_file in (PROJECT_ROOT / folder).rglob("*"):
            if src_file.is_file() and "__pycache__" not in src_file.parts:
                line_count = len(src_file.read_text(encoding="utf-8").splitlines())
                assert line_count < 300, f"{src_file.relative_to(PROJECT_ROOT)} 줄 수 초과: {line_count}"

    app_tsx = (PROJECT_ROOT / "frontend" / "src" / "App.tsx").read_text(encoding="utf-8")
    drawer_tsx = (PROJECT_ROOT / "frontend" / "src" / "components" / "DailyBriefingDrawer.tsx").read_text(encoding="utf-8")
    client_ts = (PROJECT_ROOT / "frontend" / "src" / "api" / "client.ts").read_text(encoding="utf-8")

    assert "AbortSignal" in client_ts

    # AGENTS.md 5-5 타입 안전 경계: 프론트엔드 소스에 `any`와 비검증 타입 단언(`as T`)이 없어야 한다(`as const`만 허용).
    # 외부 JSON은 unknown으로 받아 src/api/guards.ts 런타임 가드로 좁힌다.
    guards_ts = (PROJECT_ROOT / "frontend" / "src" / "api" / "guards.ts").read_text(encoding="utf-8")
    assert "value is T" in guards_ts and "ApiContractError" in client_ts
    type_assertion_re = re.compile(r"\bas\s+(?!const\b)[A-Za-z_{(\[]")
    explicit_any_re = re.compile(r":\s*any\b|<any>")
    for ts_file in sorted((PROJECT_ROOT / "frontend" / "src").rglob("*.ts*")):
        for line_no, line in enumerate(ts_file.read_text(encoding="utf-8").splitlines(), start=1):
            code = line.split("//", 1)[0]
            if code.lstrip().startswith(("*", "/*", "import ")):
                continue
            location = f"{ts_file.relative_to(PROJECT_ROOT)}:{line_no}"
            assert not type_assertion_re.search(code), f"비검증 타입 단언(as) 발견: {location}"
            assert not explicit_any_re.search(code), f"명시적 any 발견: {location}"
    assert "requestSeqRef" in app_tsx and "AbortController" in app_tsx
    assert "key={currentUser}" in app_tsx
    assert "AbortController" in drawer_tsx and "[userId]" in drawer_tsx


def test_contract_checker_passes_and_detects_drift(tmp_path: Path) -> None:
    ok_proc = subprocess.run([sys.executable, "-B", str(CONTRACT_CHECK)], capture_output=True, text=True)
    assert ok_proc.returncode == 0
    assert "[OK]" in ok_proc.stdout

    drifted_ts = tmp_path / "drifted_api.ts"
    real_ts = (PROJECT_ROOT / "frontend" / "src" / "types" / "api.ts").read_text(encoding="utf-8")
    drifted_ts.write_text(real_ts.replace("estimated_minutes: number;", "estimatedMinutes: number;"), encoding="utf-8")

    bad_proc = subprocess.run(
        [sys.executable, "-B", str(CONTRACT_CHECK), "--ts-file", str(drifted_ts)],
        capture_output=True,
        text=True,
    )
    assert bad_proc.returncode == 1
    assert "TaskRead" in bad_proc.stderr


@pytest.mark.asyncio
async def test_mcpserver_inspector_tools_return_live_metadata() -> None:
    import daypilot_dev_mcp

    routes_info = daypilot_dev_mcp.inspect_openapi_routes()
    assert routes_info["route_count"] >= 10
    paths = {r["path"] for r in routes_info["routes"]}
    assert "/api/goals/decompose" in paths
    assert "/api/confirmations/{confirmation_id}/resolve" in paths

    glossary = daypilot_dev_mcp.inspect_domain_glossary()
    assert glossary["enums"]["TaskStatus"] == ["TODO", "IN_PROGRESS", "DONE"]
    assert "Goal" in glossary["glossary"]
    assert glossary["bulk_confirm_unfinished_threshold"] == 3

    cols = await daypilot_dev_mcp.inspect_db_schema_columns("daypilot_nonexistent_schema")
    assert len(cols) >= 15
    assert {c["table_name"] for c in cols} == {"goals", "tasks", "time_blocks", "pending_confirmations"}
