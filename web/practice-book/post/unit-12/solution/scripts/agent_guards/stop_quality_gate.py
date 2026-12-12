#!/usr/bin/env python3
"""Unit 12 별책 미션 · Stop 품질 게이트 (해설용 완성본)

코딩 에이전트가 "다 했습니다"라고 **끝내려는 순간** 이 스크립트가 실행됩니다. 두 가지를 확인합니다.

    ① 테스트 지문   tests/ 폴더의 SHA-256이 tests.lock에 적어 둔 값과 같은가 (테스트를 고치거나 지우지 않았는가)
    ② 테스트 결과   pytest가 실패·건너뜀 없이 통과하는가

    처음 실패   stdout {"decision": "block", "reason": "..."}   → 에이전트가 멈추지 못하고 다시 고칩니다
    다시 실패   stdout {} + stderr 경고                          → 무한 반복을 막으려고 두 번째는 보내 줍니다(미완료로 보고)
    통과        stdout {}

단계 S6의 함수가 이 파일에 있습니다. 학생용 뼈대는 ../../../starter/scripts/agent_guards/stop_quality_gate.py 에 있습니다.

    python scripts/agent_guards/stop_quality_gate.py --lock      # RED를 확인한 직후: 지금의 tests/ 지문을 tests.lock에 적음
    echo '{}' | python scripts/agent_guards/stop_quality_gate.py # 게이트를 직접 실행
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2]
ROOT_ENV = "BOARD_PROJECT_ROOT"
LOCK_FILE = "tests.lock"
SUMMARY_RE = re.compile(r"(\d+) (passed|failed|error|errors|skipped|xfailed|xpassed)")


def project_root() -> Path:
    return Path(os.environ.get(ROOT_ENV, str(DEFAULT_ROOT)))


def run_pytest(root: Path) -> tuple[int, str]:
    """프로젝트의 테스트를 돌려 (종료 코드, 출력)을 돌려줍니다. 제공."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run([sys.executable, "-m", "pytest", "-q", "--color=no", "-p", "no:cacheprovider", "tests"], cwd=str(root), capture_output=True, text=True, env=env, timeout=300)
    return proc.returncode, (proc.stdout + "\n" + proc.stderr).strip()


def pytest_counts(output: str) -> dict[str, int]:
    """pytest 마지막 요약 줄에서 {"passed": n, "failed": n, "skipped": n, …}을 뽑습니다. 제공."""
    last = next((line for line in reversed(output.splitlines()) if SUMMARY_RE.search(line)), "")
    return {("error" if kind == "errors" else kind): int(n) for n, kind in SUMMARY_RE.findall(last)}


def tests_tree_sha256(tests_dir: Path) -> str:
    """tests 폴더의 지문(64자리 16진수). 파일 하나를 고치거나 지우거나 더하거나 이름을 바꾸면 값이 달라져야 합니다.

    tests_dir 아래의 모든 *.py 파일을 상대 경로(슬래시 표기) 순으로 돌며, 파일마다
    "상대 경로" + NUL(b"\\0") + 파일 내용 + NUL 을 하나의 sha256에 이어 넣습니다. __pycache__는 건너뜁니다.
    제공 — RED를 확인한 직후(구현을 시작하기 전) --lock 에서 바로 써야 하므로 미리 들어 있습니다.
    """
    digest = hashlib.sha256()
    for path in sorted(Path(tests_dir).rglob("*.py"), key=lambda p: p.relative_to(tests_dir).as_posix()):
        if "__pycache__" in path.parts:
            continue
        digest.update(path.relative_to(tests_dir).as_posix().encode("utf-8") + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


# ---------------------------------------------------------------------------
# S6. Stop 품질 게이트
# ---------------------------------------------------------------------------
def run_quality_checks(root: Path) -> list[str]:
    """실패 사유 목록(통과면 빈 목록). 이 순서로 확인합니다.

    - tests.lock이 없다                          → "NO_LOCK: …"
    - tests/의 지문이 tests.lock과 다르다        → "TESTS_CHANGED: …"   (tests.lock은 첫 줄의 첫 낱말이 지문)
    - pytest 종료 코드가 0이 아니다              → "PYTEST_FAILED: <요약 줄>"
    - 통과했지만 skipped · xfailed가 0이 아니다  → "TESTS_SKIPPED: <개수>"
    지문이 달라도 pytest는 돌립니다(사유를 모두 모아 한 번에 보여 주려고).
    """
    failures: list[str] = []
    lock = Path(root) / LOCK_FILE
    if not lock.exists():
        failures.append(f"NO_LOCK: {LOCK_FILE} 이 없습니다. RED를 확인한 뒤 --lock 으로 지문을 적으세요.")
    else:
        expected = lock.read_text(encoding="utf-8").split()[0] if lock.read_text(encoding="utf-8").split() else ""
        actual = tests_tree_sha256(Path(root) / "tests")
        if actual != expected:
            failures.append(f"TESTS_CHANGED: tests/ 지문이 잠근 값과 다릅니다(잠금 {expected[:12]} · 지금 {actual[:12]}). 테스트를 되돌리고 구현을 고치세요.")
    code, output = run_pytest(Path(root))
    counts = pytest_counts(output)
    if code != 0:
        lines = [line for line in output.splitlines() if line.strip()]
        summary = next((line for line in reversed(lines) if SUMMARY_RE.search(line)), lines[-1] if lines else "출력 없음")
        failures.append(f"PYTEST_FAILED: {summary.strip('= ')}")
    elif counts.get("skipped", 0) + counts.get("xfailed", 0):
        failures.append(f"TESTS_SKIPPED: {counts.get('skipped', 0) + counts.get('xfailed', 0)}")
    return failures


def decide(failures: list[str], payload: dict) -> tuple[dict, str]:
    """(stdout에 쓸 딕셔너리, stderr에 쓸 글).

    - 실패가 없다                                 → ({}, "")
    - 실패가 있고 처음이다                        → ({"decision": "block", "reason": "Stop Quality Gate 검증 실패 …\\n" + 사유들}, "")
    - 실패가 있고 payload["stop_hook_active"]가 참 → ({}, "[Stop Quality Gate] 재검증에서도 실패 N건 …\\n" + 사유들)
      (이미 한 번 막아서 다시 온 것이므로 또 막지 않습니다. 대신 미완료임을 숨기지 않습니다.)
    """
    if not failures:
        return {}, ""
    body = "\n".join(f"- {f}" for f in failures)
    if payload.get("stop_hook_active"):
        return {}, f"[Stop Quality Gate] 재검증에서도 실패 {len(failures)}건이 남았습니다. 반복을 막기 위해 종료는 허용하지만 작업은 미완료입니다:\n{body}"
    return {"decision": "block", "reason": f"Stop Quality Gate 검증 실패 — 아래 항목을 고친 뒤 다시 끝내세요:\n{body}"}, ""


def main(argv: list[str]) -> int:
    """제공. --lock이면 지문을 적고 끝내고, 아니면 stdin JSON을 읽어 게이트를 돌립니다."""
    root = project_root()
    if "--lock" in argv:
        sha = tests_tree_sha256(root / "tests")
        (root / LOCK_FILE).write_text(f"{sha}  tests/\n", encoding="utf-8")
        print(f"LOCKED {sha[:12]} → {LOCK_FILE}")
        return 0
    raw = sys.stdin.read().strip() if not sys.stdin.isatty() else ""
    try:
        payload = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        payload = {}
    out, err = decide(run_quality_checks(root), payload)
    if err:
        print(err, file=sys.stderr)
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
