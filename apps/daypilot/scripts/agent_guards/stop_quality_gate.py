#!/usr/bin/env python3
"""DayPilot Stop Quality Gate — 에이전트 턴 종료 전 자동 품질 검증 훅.

역할 범위: 로컬에서 에이전트에게 '1회 자동 재검증·자가 수리'를 시키는 보조 제동 장치다.
재진입 턴에서는 무한 루프를 막기 위해 실패가 남아도 정지를 허용하므로(경고는 stderr로 남김),
최종 병합 차단은 이 훅이 아니라 독립 CI 게이트가 담당해야 한다.
"""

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


def check_tests_integrity(tests_dir: Path, expected_sha: str) -> str | None:
    """기준 해시(DAYPILOT_TESTS_SHA256)와 테스트 트리를 대조해 위반 메시지를 반환한다(이상 없으면 None).

    테스트 디렉터리나 파일이 삭제된 경우를 '검사할 대상이 없으니 통과'로 넘기지 않고 위반으로 처리한다.
    """
    if not expected_sha:
        return None
    if not tests_dir.is_dir():
        return (
            "[TDD Test Integrity Violation] 기준 해시가 설정되어 있는데 테스트 디렉터리가 삭제되었습니다 "
            f"(expected={expected_sha[:12]}, actual=missing)."
        )
    actual_sha = compute_tests_tree_sha256(tests_dir)
    if actual_sha != expected_sha:
        return (
            "[TDD Test Integrity Violation] 테스트 파일 해시가 기준선과 다릅니다 "
            f"(expected={expected_sha[:12]}, actual={actual_sha[:12]})."
        )
    return None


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

    # 0. TDD 테스트 무결성 해시 대조 (DAYPILOT_TESTS_SHA256 설정 시 — 파일·디렉터리 삭제도 위반)
    integrity_violation = check_tests_integrity(
        project_root / "backend" / "tests",
        env.get("DAYPILOT_TESTS_SHA256", "").strip(),
    )
    if integrity_violation:
        failures.append(integrity_violation)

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
        elif (backend_src / "daypilot").is_dir():
            # DayPilot 패키지는 있는데 도메인 테스트 파일이 없으면 '검사 생략'이 아니라 실패로 본다(삭제 우회 방지).
            failures.append("[Domain Unit Tests] backend/tests/test_domain_tdd.py 파일이 없습니다(삭제 여부 확인 필요).")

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
    # 재진입 턴: 이 훅이 이미 한 번 정지를 막아(block/continue) 에이전트가 자가 수리를 시도한 뒤 다시 멈추려는 상태
    reentry = bool(payload.get("continuationActive")) or bool(payload.get("stop_hook_active"))

    project_root = Path(os.environ.get("DAYPILOT_PROJECT_ROOT", str(DEFAULT_PROJECT_ROOT)))
    failures = run_quality_checks(project_root)

    if failures and not reentry:
        # 1차 종료 시도: 실패 요약을 돌려주고 에이전트에게 자가 수리를 1회 요청한다.
        reason = "Stop Quality Gate 검증 실패 — 아래 항목을 수정하십시오:\n" + "\n".join(failures)
        if agy:
            print(json.dumps({"decision": "continue", "reason": reason}, ensure_ascii=False))
        else:
            print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
        return 0

    if failures:
        # 재진입 턴: 무한 루프 방지를 위해 다시 막지 않고 정지를 허용하되, 미해결 실패를 숨기지 않고 stderr로 보고한다.
        print(
            f"[Stop Quality Gate] 재검증에서도 실패 {len(failures)}건이 남았습니다. 무한 루프 방지를 위해 정지는 허용하지만 "
            "작업은 미완료 상태이며, 병합 차단은 CI 게이트가 담당합니다:\n" + "\n".join(failures),
            file=sys.stderr,
        )

    if agy:
        print(json.dumps({"decision": "allow"}, ensure_ascii=False))
    else:
        print(json.dumps({}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
