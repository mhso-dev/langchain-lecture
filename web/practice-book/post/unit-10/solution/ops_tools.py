"""Unit 10 별책 미션 · 운영 도구 (해설용 완성본)

띄우기 전에 확인하고(S1), 클라우드 설정을 점검하고(S5), 배포해도 되는지 판정하는(S7) 작은 함수들입니다.

    S1  프리플라이트            load_env_file · missing_env · port_in_use · preflight
    S5  보안 그룹 · 예산 알람    audit_security_group · audit_billing_alarm
    S7  배포 게이트              deploy_gate   (run_smoke_tests는 제공 함수)

이 서비스는 실제 OpenAI 모델을 부릅니다. OPENAI_API_KEY는 셸 환경변수나 스택의 .env에 두고, compose.yaml이 api 컨테이너에만
넘깁니다. 프리플라이트는 키가 '있는지'만 확인합니다. 키 값은 어디에도 출력하지 않습니다.

명령으로 실행 (이 파일이 있는 폴더에서):
    uv run python ops_tools.py preflight          # 띄우기 전 점검
    uv run python ops_tools.py gate               # 스모크 테스트(전체) + 백업 확인 → DEPLOY_OK / DEPLOY_BLOCK
    uv run python ops_tools.py gate --live        # 운영 중인 스택용: 읽기 전용 테스트만 돌립니다(데이터를 바꾸지 않음)
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUIRED_ENV = ("POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB")
API_KEY_NAME = "OPENAI_API_KEY"  # 파일(.env)과 셸 환경 변수 어느 쪽에 있어도 됩니다
KEY_HELP = ("OPENAI_API_KEY가 없습니다. 이 미션의 API는 실제 OpenAI 모델을 부릅니다. 셸에서 export OPENAI_API_KEY=... 하거나 "
            "저장소 루트 .env(또는 이 폴더의 .env)에 OPENAI_API_KEY=... 한 줄을 넣은 뒤 다시 실행하세요.")
WEAK_PASSWORDS = {"", "change-me-before-use", "password", "postgres", "1234"}


def ensure_openai_key(*env_files: Path) -> bool:
    """(제공 함수) 키가 프로세스 환경에 없으면 .env에서 OPENAI_API_KEY 한 값만 읽어 이 프로세스 환경에 넣습니다.

    찾는 순서: 이미 있는 환경변수 → 넘겨받은 파일들 → 지금 폴더에서 위로 올라가며 처음 만나는 .env.
    이렇게 넣은 값은 이 프로세스가 부르는 docker compose에만 전달됩니다. 파일에 쓰지 않고, 출력하지 않습니다. 찾았으면 True.
    """
    if os.environ.get(API_KEY_NAME, "").strip():
        return True
    upward = [folder / ".env" for folder in (Path.cwd(), *Path.cwd().parents)]
    first_upward = next((path for path in upward if path.is_file()), None)
    for path in [*env_files, *([first_upward] if first_upward else [])]:
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            key, sep, value = line.strip().partition("=")
            value = value.strip().strip('"').strip("'")
            if sep and key.strip() == API_KEY_NAME and value:
                os.environ[API_KEY_NAME] = value
                return True
    return False


# ---------------------------------------------------------------------------
# S1. 프리플라이트 — 포트 · 프로세스 · 환경 변수
# ---------------------------------------------------------------------------
def load_env_file(path: Path) -> dict[str, str]:
    """KEY=VALUE 줄만 읽습니다. 빈 줄과 # 주석은 건너뜁니다. 파일이 없으면 빈 dict."""
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def missing_env(env: dict[str, str], required: tuple[str, ...] = REQUIRED_ENV) -> list[str]:
    """없거나 비어 있는 필수 값의 이름 목록."""
    return [key for key in required if not env.get(key)]


def port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    """그 포트에서 누가 듣고 있으면 True. 접속을 시도해 보고 바로 끊습니다."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex((host, port)) == 0


def listening_process(port: int) -> dict | None:
    """그 포트를 쥔 프로세스의 {pid, command}. lsof가 없거나 아무도 없으면 None."""
    try:
        out = subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN"], capture_output=True, text=True, timeout=5).stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    rows = out.strip().splitlines()[1:]
    if not rows:
        return None
    cols = rows[0].split()
    return {"pid": int(cols[1]), "command": cols[0]}


def preflight(env_file: Path, ports: tuple[int, ...], process_env: dict | None = None) -> dict:
    """띄우기 전에 걸리는 것을 모읍니다. {"ok": bool, "problems": [...]}

    OPENAI_API_KEY는 .env 파일이나 셸 환경변수(process_env, 기본은 os.environ) 어느 한쪽에만 있어도 됩니다.
    """
    env = load_env_file(env_file)
    shell = os.environ if process_env is None else process_env
    problems: list[str] = []
    if not env:
        problems.append(f"ENV_FILE_MISSING:{env_file.name}")
    problems += [f"ENV_MISSING:{key}" for key in missing_env(env)]
    if not env.get(API_KEY_NAME) and not str(shell.get(API_KEY_NAME, "")).strip():
        problems.append(f"ENV_MISSING:{API_KEY_NAME}")
    if env.get("POSTGRES_PASSWORD", "x") in WEAK_PASSWORDS:
        problems.append("WEAK_PASSWORD:POSTGRES_PASSWORD")
    for port in ports:
        if port_in_use(port):
            owner = listening_process(port)
            problems.append(f"PORT_IN_USE:{port}" + (f"({owner['command']} pid={owner['pid']})" if owner else ""))
    return {"ok": not problems, "problems": problems}


# ---------------------------------------------------------------------------
# S7. 배포 게이트
# ---------------------------------------------------------------------------
def run_smoke_tests(base_url: str, tests_dir: Path | None = None, readonly: bool = False) -> dict:
    """pytest를 하위 프로세스로 돌려 {"passed", "failed", "errors", "skipped", "exit_code", "tail"}로 정리합니다. (제공 함수)

    readonly=True면 SMOKE_READONLY=1로 돌립니다. 데이터를 바꾸는 테스트는 건너뛰므로 운영 중인 스택에 써도 됩니다.
    """
    tests_dir = tests_dir or HERE / "tests"
    proc = subprocess.run([sys.executable, "-m", "pytest", str(tests_dir), "-q", "--color=no", "-p", "no:cacheprovider"],
                          capture_output=True, text=True,
                          env={**os.environ, "BASE_URL": base_url, "PYTHONDONTWRITEBYTECODE": "1", "SMOKE_READONLY": "1" if readonly else "0"})
    last = (proc.stdout.strip().splitlines() or [""])[-1]

    def count(word: str) -> int:
        m = re.search(rf"(\d+) {word}", last)
        return int(m.group(1)) if m else 0

    return {"passed": count("passed"), "failed": count("failed"), "errors": count("error"), "skipped": count("skipped"),
            "exit_code": proc.returncode, "tail": last}


def deploy_gate(base_url: str, backups_dir: Path, max_backup_age_sec: int = 3600, min_tests: int = 6,
                now: float | None = None, tests_dir: Path | None = None, readonly: bool = False) -> dict:
    """배포해도 되는가. 하나라도 걸리면 DEPLOY_BLOCK이고, 걸린 이유를 모두 적습니다.

    반환: {"verdict": "DEPLOY_OK" | "DEPLOY_BLOCK", "reasons": [...], "smoke": {...}, "latest_backup": 파일 이름 | None}
    """
    reasons: list[str] = []
    smoke = run_smoke_tests(base_url, tests_dir, readonly)
    if smoke["exit_code"] != 0 or smoke["failed"] or smoke["errors"]:
        reasons.append(f"SMOKE_FAILED({smoke['tail']})")
    elif smoke["passed"] < min_tests:  # 테스트가 0개여도 pytest는 '실패 없음'입니다. 통과 개수를 봅니다.
        reasons.append(f"TOO_FEW_TESTS({smoke['passed']}<{min_tests})")
    dumps = sorted(backups_dir.glob("*.dump"), key=lambda p: p.stat().st_mtime) if backups_dir.exists() else []
    if not dumps:
        reasons.append("NO_BACKUP")
    else:
        age = int((now or time.time()) - dumps[-1].stat().st_mtime)
        if dumps[-1].stat().st_size == 0:
            reasons.append(f"EMPTY_BACKUP({dumps[-1].name})")
        elif age > max_backup_age_sec:
            reasons.append(f"STALE_BACKUP({dumps[-1].name},{age}s)")
    return {"verdict": "DEPLOY_BLOCK" if reasons else "DEPLOY_OK", "reasons": reasons, "smoke": smoke,
            "latest_backup": dumps[-1].name if dumps else None}


# ---------------------------------------------------------------------------
# S5. 보안 그룹 · 예산 알람 점검 (AWS에 실제로 접속하지 않습니다 — 설정 파일만 읽습니다)
# ---------------------------------------------------------------------------
PUBLIC = ("0.0.0.0/0", "::/0")
PUBLIC_OK_PORTS = {80, 443}


def audit_security_group(rules: list[dict]) -> list[str]:
    """인바운드 규칙 목록에서 위험한 것을 찾아 코드 목록으로 돌려줍니다. 빈 목록이면 통과.

    규칙 모양: {"port": 22, "cidr": "203.0.113.7/32", "description": "..."}
    """
    problems: list[str] = []
    for rule in rules:
        port, cidr = int(rule["port"]), rule["cidr"]
        if cidr in PUBLIC and port not in PUBLIC_OK_PORTS:
            problems.append(f"PUBLIC_PORT:{port}")
        if port == 22 and not cidr.endswith("/32"):
            problems.append("SSH_NOT_SINGLE_IP")
        if not rule.get("description"):
            problems.append(f"NO_DESCRIPTION:{port}")
    open_ports = {int(r["port"]) for r in rules}
    if not open_ports & PUBLIC_OK_PORTS:
        problems.append("NO_WEB_PORT")
    return sorted(set(problems))


def audit_billing_alarm(alarm: dict, max_threshold_usd: float = 20.0) -> list[str]:
    """예산 알람 설정 점검: 한도가 있고, 너무 높지 않고, 알림 받을 곳이 있어야 합니다."""
    problems: list[str] = []
    threshold = alarm.get("threshold_usd")
    if not isinstance(threshold, (int, float)) or threshold <= 0:
        problems.append("NO_THRESHOLD")
    elif threshold > max_threshold_usd:
        problems.append(f"THRESHOLD_TOO_HIGH:{threshold}")
    if not alarm.get("notify"):
        problems.append("NO_NOTIFY_TARGET")
    return problems


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else ""
    env_file = HERE / os.environ.get("ENV_FILE", ".env")
    env = load_env_file(env_file)
    proxy_port = int(env.get("PROXY_PORT", "18080"))
    if command == "preflight":
        result = preflight(env_file, (int(env.get("DB_PORT", "25439")), proxy_port))
        print("PREFLIGHT_OK" if result["ok"] else "PREFLIGHT_BLOCK " + " ".join(result["problems"]))
        return 0 if result["ok"] else 1
    if command == "gate":
        live = "--live" in argv  # 운영 중인 스택: 읽기 전용 테스트만, 통과해야 하는 최소 개수도 그만큼 낮춥니다
        result = deploy_gate(f"http://127.0.0.1:{proxy_port}", HERE / "backups", readonly=live, min_tests=3 if live else 6)
        print(json.dumps(result, ensure_ascii=False, indent=1))
        print(result["verdict"], " ".join(result["reasons"]))
        return 0 if result["verdict"] == "DEPLOY_OK" else 1
    print("사용법: python ops_tools.py [preflight | gate | gate --live]")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
