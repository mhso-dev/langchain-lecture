#!/usr/bin/env python3
"""DayPilot Stop Quality Gate — 에이전트 턴 종료 전 자동 품질 검증 훅."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

DEFAULT_PROJECT_ROOT = Path(__file__).resolve().parents[2]

AGY_STOP_KEYS = {
    "continuationActive",
    "toolCall",
    "executionNum",
    "terminationReason",
    "fullyIdle",
    "conversationId",
    "workspacePaths",
}


def is_agy_payload(payload: dict[str, Any]) -> bool:
    return (
        any(key in payload for key in AGY_STOP_KEYS)
        or payload.get("client") == "agy"
        or payload.get("agentPlatform") == "agy"
    )


def compute_tests_tree_sha256(tests_dir: Path) -> str:
    """테스트 디렉터리 내 모든 파일의 결정론적 트리 SHA-256 해시를 계산한다."""
    digest = hashlib.sha256()
    if not tests_dir.exists():
        return digest.hexdigest()

    files = sorted(
        (
            p
            for p in tests_dir.rglob("*")
            if p.is_file()
            and "__pycache__" not in p.parts
            and ".pytest_cache" not in p.parts
            and p.suffix not in {".pyc", ".pyo"}
            and p.name != ".DS_Store"
        ),
        key=lambda p: p.relative_to(tests_dir).as_posix(),
    )
    for file_path in files:
        rel = file_path.relative_to(tests_dir).as_posix()
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(file_path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _run_step(cmd: list[str], cwd: Path, env: dict[str, str]) -> tuple[bool, str]:
    proc = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, timeout=60)
    if proc.returncode == 0:
        return True, ""
    detail = (proc.stdout + "\n" + proc.stderr).strip()
    return False, detail[:600]


def run_quality_checks(project_root: Path) -> list[str]:
    """품질 게이트 및 TDD 테스트 해시 무결성을 순차 실행하고 실패 항목 목록을 반환한다."""
    if os.environ.get("DAYPILOT_STOP_FORCE_FAIL") == "1":
        return ["[Forced Failure] DAYPILOT_STOP_FORCE_FAIL=1 테스트 강제 실패"]

    failures: list[str] = []
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    backend_src = project_root / "backend" / "src"
    existing_py_path = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = f"{backend_src}:{existing_py_path}" if existing_py_path else str(backend_src)

    # 0. TDD 테스트 무결성 해시 대조 (DAYPILOT_TESTS_SHA256 설정 시)
    expected_sha = env.get("DAYPILOT_TESTS_SHA256", "").strip()
    if expected_sha:
        tests_dir = project_root / "backend" / "tests"
        actual_sha = compute_tests_tree_sha256(tests_dir) if tests_dir.exists() else ""
        if actual_sha != expected_sha:
            failures.append(
                f"[TDD Test Integrity Violation] 테스트 파일 해시가 기준선과 다릅니다 "
                f"(expected={expected_sha[:12]}, actual={actual_sha[:12] or 'missing'})."
            )

    with tempfile.TemporaryDirectory() as pycache_dir:
        env["PYTHONPYCACHEPREFIX"] = pycache_dir

        # 1. Python 문법 컴파일 (바이트코드 캐시 오염 방지)
        if backend_src.exists():
            ok, out = _run_step(
                [sys.executable, "-B", "-m", "compileall", "-q", str(backend_src)],
                project_root,
                env,
            )
            if not ok:
                failures.append(f"[Python Compile] {out}")
            ruff_bin = shutil.which("ruff")
            if ruff_bin:
                ok, out = _run_step(
                    [ruff_bin, "check", "--isolated", "--select", "E9,F63,F7,F82", str(backend_src)],
                    project_root,
                    env,
                )
                if not ok:
                    failures.append(f"[Ruff Syntax/Name Check] {out}")

        # 2. API 계약 동기화 검사
        contract_script = project_root / "scripts" / "check_api_types.py"
        if contract_script.exists():
            ok, out = _run_step([sys.executable, "-B", str(contract_script)], project_root, env)
            if not ok:
                failures.append(f"[API Contract Sync] {out}")

        # 3. 빠른 도메인 단위 테스트
        domain_test = project_root / "backend" / "tests" / "test_domain_tdd.py"
        if domain_test.exists():
            uv_bin = shutil.which("uv")
            pytest_cmd = (
                [uv_bin, "run", "pytest", "-p", "no:cacheprovider", str(domain_test), "-q"]
                if uv_bin
                else [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", str(domain_test), "-q"]
            )
            ok, out = _run_step(pytest_cmd, project_root, env)
            if not ok:
                failures.append(f"[Domain Unit Tests] {out}")

        # 4. 프론트엔드 TypeScript 타입 체크 (node_modules 설치 시)
        tsc_bin = project_root / "frontend" / "node_modules" / ".bin" / "tsc"
        if tsc_bin.exists():
            ok, out = _run_step([str(tsc_bin), "--noEmit"], project_root / "frontend", env)
            if not ok:
                failures.append(f"[Frontend tsc --noEmit] {out}")

    return failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DayPilot Stop Quality Gate")
    parser.add_argument("--platform", choices=["agy", "codex", "claude"], default=None)
    cli_args = parser.parse_args(argv)

    raw = sys.stdin.read().strip()
    payload: dict[str, Any] = {}
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                payload = parsed
        except json.JSONDecodeError:
            payload = {}

    agy = (cli_args.platform == "agy") if cli_args.platform else is_agy_payload(payload)

    # 무한 루프 방지: 이미 재시도 루프가 활성화된 경우 즉시 통과 반환
    if bool(payload.get("continuationActive")) or bool(payload.get("stop_hook_active")):
        if agy:
            print(json.dumps({"decision": "allow"}, ensure_ascii=False))
        else:
            print(json.dumps({}, ensure_ascii=False))
        return 0

    project_root = Path(os.environ.get("DAYPILOT_PROJECT_ROOT", str(DEFAULT_PROJECT_ROOT)))
    failures = run_quality_checks(project_root)

    if failures:
        reason = "Stop Quality Gate 검증 실패 — 아래 항목을 수정하십시오:\n" + "\n".join(failures)
        if agy:
            print(json.dumps({"decision": "continue", "reason": reason}, ensure_ascii=False))
        else:
            print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
        return 0

    if agy:
        print(json.dumps({"decision": "allow"}, ensure_ascii=False))
    else:
        print(json.dumps({}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
