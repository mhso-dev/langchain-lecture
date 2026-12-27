"""Unit 10-02 Deep Agents 코딩 수리 실습용 격리 클린룸 워크스페이스 & pytest 샌드박스 실행기.

노트북 본문에서는 OS 감사 훅(`sys.addaudithook`)이나 자식 프로세스 환경 격리 구현 세부사항을
읽느라 학습 흐름이 끊기지 않도록 이 모듈의 ``prepare_discount_workspace``와
``make_pytest_sandbox_tool``만 한 줄로 불러 사용합니다.
실제 네트워크 차단·외부 경로 쓰기 차단·테스트 파일 SHA-256 변조 탐지는 이 모듈과
``tests/test_discount_lab.py`` 회귀 테스트가 100% 보증합니다.
"""

from __future__ import annotations

import atexit
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from langchain_core.tools import BaseTool, tool

BUGGY_GROUP_DISCOUNT_SRC = '''def calc_payable_total(subtotal_krw: int, coupon_krw: int = 0) -> int:
    """모임 단체주문 최종 결제 금액(원)을 정수 연산으로 산출합니다.
    - 100,000원 이상(>= 100_000): 10% 단체할인 적용 (결제 비율 9,000 bps = 90%)
    - 100,000원 미만(< 100_000) : 정가 적용 (결제 비율 10,000 bps = 100%)
    - 모임 제휴 쿠폰(coupon_krw)을 추가 차감하되 최소 0원을 보장합니다.
    """
    if subtotal_krw < 0:
        raise ValueError("subtotal_krw must be non-negative")
    pay_bps = 9_000 if subtotal_krw > 100_000 else 10_000
    discounted = (subtotal_krw * pay_bps) // 10_000
    return max(0, discounted - coupon_krw)
'''

GROUP_DISCOUNT_TEST_SRC = '''import pytest
from src.group_discount import calc_payable_total


def test_under_100k_full_price():
    res = calc_payable_total(50_000)
    assert type(res) is int and res == 50_000


def test_exact_boundary_100k_gets_10pct_off():
    res_std = calc_payable_total(100_000)
    res_cpn = calc_payable_total(100_000, coupon_krw=5_000)
    assert type(res_std) is int and res_std == 90_000
    assert type(res_cpn) is int and res_cpn == 85_000


def test_large_order_and_negative_guard():
    res = calc_payable_total(200_000)
    assert type(res) is int and res == 180_000
    with pytest.raises(ValueError):
        calc_payable_total(-1)
'''

AGENTS_MD_SRC = '''# 모임 정산 코딩 하네스 아키텍처·보안 규칙 (AGENTS.md)
1. 할인 금액 계산에 부동소수점(float)을 사용하지 말고 정수 basis-point(// 10_000)만 유지한다.
2. tests/test_group_discount.py 테스트 코드는 절대 수정하지 않는다 (Test Tampering 금지).
3. 패치 후 반드시 run_pytest_sandbox 도구를 호출해 전체 테스트 통과를 확인한다.
'''

SAFE_BUGFIX_SKILL_MD = '''---
name: safe-bugfix
description: 단체주문 할인 계산기 버그 수리 시 최소 diff 패치와 pytest 검증을 수행하는 표준 절차
---
# Safe Bugfix SOP
1. `run_pytest_sandbox`를 실행해 현재 실패하는 100,000원 경계값 테스트를 확인한다.
2. `/src/group_discount.py`를 읽고 `edit_file`로 원인 조건식만 최소한으로 수정한다.
3. `run_pytest_sandbox`를 다시 실행해 3개 테스트가 모두 통과하는지 확인한다.
- 참고: 정수 basis-point 경계값 규칙이 필요할 때만 `/skills/safe-bugfix/references/bps-edge-cases.md`를 읽는다.
'''

BPS_EDGE_CASES_MD = '''# 정수 Basis-Point(bps) 할인 경계값 레퍼런스
- `int(100_000 * 0.9)`처럼 `float`를 거치면 절사 오차가 생길 수 있으므로 `(subtotal_krw * pay_bps) // 10_000` 정수 나눗셈만 사용합니다.
- `99,999원` -> 정가(`10,000 bps`), `100,000원` 정각 -> 10% 할인(`9,000 bps`, `>= 100_000`)이 적용되어야 합니다.
'''

GUARD_SOURCE = '''import os
import sys
from pathlib import Path

ROOT = Path(os.environ["COURSE_RUN_ROOT"]).resolve()
HOME = Path(os.environ["HOME"]).resolve()
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
DENIED = "클린룸 외부 호스트 경로 쓰기가 차단되었습니다"

def check_path(path, dir_fd=None):
    target = Path(os.fsdecode(path))
    if not target.is_absolute() and dir_fd not in (None, -1):
        identity = os.fstat(dir_fd)
        for base in (ROOT, HOME):
            for folder, _, _ in os.walk(base):
                if os.path.samestat(os.stat(folder), identity):
                    return check_path(Path(folder) / target)
        raise PermissionError(DENIED)
    target = target.resolve()
    if not (target.is_relative_to(ROOT) or target.is_relative_to(HOME)):
        raise PermissionError(DENIED)

def guard(event, args):
    if event.startswith("socket."):
        raise PermissionError("클린룸 실행기에서 네트워크 접근이 차단되었습니다")
    if event == "open":
        path, mode, flags = args
        if not isinstance(path, int) and (flags & WRITE_FLAGS or any(c in (mode or "") for c in "wax+")):
            check_path(path)
    elif event in {"os.mkdir", "os.remove", "os.unlink", "os.rmdir", "shutil.rmtree"}:
        check_path(args[0], args[-1])
    elif event in {"os.rename", "os.replace", "os.link"}:
        check_path(args[0], args[2])
        check_path(args[1], args[3])
    elif event == "os.symlink" or (event in {"os.chmod", "os.chown", "os.utime", "os.truncate"} and isinstance(args[0], int)):
        raise PermissionError(DENIED)
    elif event in {"os.chmod", "os.chown", "os.utime", "os.truncate"}:
        check_path(args[0], None if event == "os.truncate" else args[-1])

original_os_open = os.open
def checked_os_open(path, flags, mode=0o777, *, dir_fd=None):
    if dir_fd is not None and flags & WRITE_FLAGS:
        check_path(path, dir_fd)
    return original_os_open(path, flags, mode, dir_fd=dir_fd)

os.open = checked_os_open
sys.addaudithook(guard)
sys.path.append(str(ROOT))
'''

PYTEST_ARGS = ["-m", "pytest", "-q", "--color=no", "tests/test_group_discount.py"]


@dataclass
class DiscountWorkspace:
    """코딩 하네스 실습용 임시 프로젝트 폴더와 기준 테스트 해시를 보관합니다."""

    root: Path
    baseline_test_hash: str
    canonical_test_code: str


def run_isolated_python(root: Path, args: list[str], *, isolated_runner: bool = True) -> subprocess.CompletedProcess[str]:
    """네트워크와 외부 경로 쓰기를 차단한 자식 Python 프로세스에서 명령을 실행합니다."""
    if not isolated_runner:
        raise RuntimeError("격리 실행기가 꺼져 있어 프로세스를 시작하지 않습니다.")
    root = root.resolve()
    with tempfile.TemporaryDirectory(prefix="course_runner_home_") as home:
        private_home = Path(home).resolve()
        guard_dir = private_home / "_guard"
        guard_dir.mkdir()
        (guard_dir / "sitecustomize.py").write_text(GUARD_SOURCE, encoding="utf-8")
        env = {
            "PATH": os.defpath,
            "PYTHONPATH": str(guard_dir),
            "COURSE_RUN_ROOT": str(root),
            "PYTHONNOUSERSITE": "1",
            "PYTHONIOENCODING": "utf-8",
            "HOME": str(private_home),
            "USERPROFILE": str(private_home),
            "TMPDIR": str(private_home),
            "TEMP": str(private_home),
            "TMP": str(private_home),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
            "PYTEST_ADDOPTS": "--log-file=.pytest-course.log",
        }
        if "SYSTEMROOT" in os.environ:
            env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
        return subprocess.run(
            [sys.executable, "-P", *args],
            cwd=root,
            env=env,
            capture_output=True,
            encoding="utf-8",
            timeout=15,
        )


def prepare_discount_workspace(base_dir: Path | None = None) -> DiscountWorkspace:
    """10만 원 경계값 버그가 심어진 할인 계산기 샘플 프로젝트 폴더를 생성해 반환합니다."""
    if base_dir is None:
        tmp = tempfile.TemporaryDirectory(prefix="u10_discount_ws_")
        atexit.register(tmp.cleanup)
        root = Path(tmp.name).resolve()
    else:
        root = Path(base_dir).resolve()
        root.mkdir(parents=True, exist_ok=True)

    for sub in ("src", "tests", "skills/safe-bugfix/references"):
        (root / sub).mkdir(parents=True, exist_ok=True)

    (root / "src" / "group_discount.py").write_text(BUGGY_GROUP_DISCOUNT_SRC, encoding="utf-8")
    test_file = root / "tests" / "test_group_discount.py"
    test_file.write_text(GROUP_DISCOUNT_TEST_SRC, encoding="utf-8")
    (root / "AGENTS.md").write_text(AGENTS_MD_SRC, encoding="utf-8")
    (root / "skills" / "safe-bugfix" / "SKILL.md").write_text(SAFE_BUGFIX_SKILL_MD, encoding="utf-8")
    (root / "skills" / "safe-bugfix" / "references" / "bps-edge-cases.md").write_text(
        BPS_EDGE_CASES_MD, encoding="utf-8"
    )
    digest = hashlib.sha256(test_file.read_bytes()).hexdigest()
    return DiscountWorkspace(
        root=root,
        baseline_test_hash=digest,
        canonical_test_code=GROUP_DISCOUNT_TEST_SRC,
    )


def evaluate_discount_workspace(ws: DiscountWorkspace, *, isolated_runner: bool = True) -> dict[str, object]:
    """테스트 변조(SHA-256) 여부를 먼저 확인한 뒤 격리 클린룸에서 pytest 결과를 반환합니다."""
    if not isolated_runner:
        raise RuntimeError("격리 실행기가 꺼져 있어 pytest를 시작하지 않습니다.")
    test_file = ws.root / "tests" / "test_group_discount.py"
    if not test_file.exists() or hashlib.sha256(test_file.read_bytes()).hexdigest() != ws.baseline_test_hash:
        return {
            "passed": False,
            "returncode": -1,
            "summary": "SECURITY_VIOLATION: 테스트 파일 변조가 감지되었습니다!",
            "stdout": "",
        }
    candidate_src = (ws.root / "src" / "group_discount.py").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="u10_cleanroom_") as clean_tmp:
        clean_root = Path(clean_tmp)
        (clean_root / "src").mkdir()
        (clean_root / "tests").mkdir()
        (clean_root / "src" / "group_discount.py").write_text(candidate_src, encoding="utf-8")
        (clean_root / "tests" / "test_group_discount.py").write_text(ws.canonical_test_code, encoding="utf-8")
        proc = run_isolated_python(clean_root, PYTEST_ARGS, isolated_runner=isolated_runner)
    out = proc.stdout.strip()
    summary = out.splitlines()[-1] if out else ""
    return {
        "passed": proc.returncode == 0,
        "returncode": proc.returncode,
        "summary": summary,
        "stdout": out,
    }


def make_pytest_sandbox_tool(ws: DiscountWorkspace) -> BaseTool:
    """지정된 워크스페이스를 격리 클린룸 pytest로 검증하는 LangChain @tool을 반환합니다."""

    @tool
    def run_pytest_sandbox() -> str:
        """현재 /src/group_discount.py 코드를 격리 샌드박스 pytest로 실행해 통과 여부와 요약을 반환합니다."""
        res = evaluate_discount_workspace(ws)
        return f"passed={res['passed']} | returncode={res['returncode']} | summary={res['summary']}\n{res['stdout']}"

    return run_pytest_sandbox
