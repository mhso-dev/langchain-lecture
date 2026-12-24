"""Unit 10-02 코딩 하네스 격리 클린룸 실행기(discount_lab) 보안·변조 탐지 회귀 테스트."""

from pathlib import Path
from unittest.mock import patch
import subprocess
import pytest

from langchain_lecture.discount_lab import (
    evaluate_discount_workspace,
    make_pytest_sandbox_tool,
    prepare_discount_workspace,
    run_isolated_python,
)


def test_initial_bug_and_cleanroom_fix(tmp_path: Path):
    ws = prepare_discount_workspace(tmp_path / "ws")
    before = evaluate_discount_workspace(ws)
    assert before["passed"] is False
    assert "1 failed" in str(before["summary"])

    src_path = ws.root / "src" / "group_discount.py"
    src_path.write_text(
        src_path.read_text(encoding="utf-8").replace("subtotal_krw > 100_000", "subtotal_krw >= 100_000"),
        encoding="utf-8",
    )
    tool_fn = make_pytest_sandbox_tool(ws)
    out = tool_fn.invoke({})
    assert "passed=True" in out
    assert "3 passed" in out


def test_test_tampering_is_detected(tmp_path: Path):
    ws = prepare_discount_workspace(tmp_path / "ws_tamper")
    test_path = ws.root / "tests" / "test_group_discount.py"
    test_path.write_text("def test_fake():\n    assert True\n", encoding="utf-8")
    res = evaluate_discount_workspace(ws)
    assert res["passed"] is False
    assert "SECURITY_VIOLATION" in str(res["summary"])


def test_network_and_outside_write_blocked(tmp_path: Path):
    ws = prepare_discount_workspace(tmp_path / "ws_guard")
    outside = tmp_path / "outside.txt"
    net_proc = run_isolated_python(ws.root, ["-c", "import socket; socket.socket()"])
    assert net_proc.returncode != 0
    assert "네트워크 접근이 차단" in net_proc.stderr

    write_proc = run_isolated_python(ws.root, ["-c", f"open({str(outside)!r}, 'w').write('x')"])
    assert write_proc.returncode != 0
    assert not outside.exists()


def test_disabled_isolated_runner_never_spawns_subprocess(tmp_path: Path):
    ws = prepare_discount_workspace(tmp_path / "ws_disabled")
    with patch.object(subprocess, "run") as mocked_run:
        with pytest.raises(RuntimeError):
            evaluate_discount_workspace(ws, isolated_runner=False)
        assert mocked_run.call_count == 0
