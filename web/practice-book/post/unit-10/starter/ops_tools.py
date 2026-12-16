"""Unit 10 별책 미션 · 운영 도구 (학생용 뼈대)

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
    # TODO(S1): path.exists()가 아니면 빈 dict. 줄마다 strip() 한 뒤 빈 줄·# 주석·'=' 없는 줄은 건너뜁니다.
    #   key, _, value = line.partition('=') — 값 양쪽의 따옴표(" 또는 ')는 벗깁니다.
    raise NotImplementedError("S1 · load_env_file 을(를) 구현하세요")


def missing_env(env: dict[str, str], required: tuple[str, ...] = REQUIRED_ENV) -> list[str]:
    """없거나 비어 있는 필수 값의 이름 목록."""
    # TODO(S1): required 순서대로, env에 없거나 빈 문자열인 이름만 모아 돌려줍니다.
    raise NotImplementedError("S1 · missing_env 을(를) 구현하세요")


def port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    """그 포트에서 누가 듣고 있으면 True. 접속을 시도해 보고 바로 끊습니다."""
    # TODO(S1): socket.socket(AF_INET, SOCK_STREAM)을 with로 열고 settimeout(0.5) 뒤 connect_ex((host, port))
    #   connect_ex가 0을 돌려주면 누가 듣고 있는 것입니다.
    raise NotImplementedError("S1 · port_in_use 을(를) 구현하세요")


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
    # TODO(S1): 문제 코드를 이 순서로 모읍니다:
    #     ① load_env_file 결과가 비었으면 'ENV_FILE_MISSING:<파일 이름>'
    #     ② missing_env의 이름마다 'ENV_MISSING:<이름>'
    #     ②-2 OPENAI_API_KEY(API_KEY_NAME)가 env(파일)에도 셸 환경(process_env, None이면 os.environ)에도 없거나 비었으면 'ENV_MISSING:OPENAI_API_KEY'
    #          — 둘 중 한쪽에만 있어도 통과입니다. 값은 확인만 하고 출력하지 않습니다.
    #     ③ POSTGRES_PASSWORD가 WEAK_PASSWORDS에 들어 있으면 'WEAK_PASSWORD:POSTGRES_PASSWORD' (값이 아예 없으면 ②에서 이미 잡혔으므로 넣지 않습니다)
    #     ④ ports의 포트마다 port_in_use면 'PORT_IN_USE:<포트>' — listening_process(port)가 있으면 뒤에 '(명령 pid=번호)'를 붙입니다.
    #   반환: {'ok': 문제가 없으면 True, 'problems': [...]}
    raise NotImplementedError("S1 · preflight 을(를) 구현하세요")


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
    # TODO(S7): ① smoke = run_smoke_tests(base_url, tests_dir, readonly)
    #      exit_code가 0이 아니거나 failed·errors가 있으면 f"SMOKE_FAILED({smoke['tail']})"
    #      그렇지 않은데 passed < min_tests면 f"TOO_FEW_TESTS({passed}<{min_tests})"  (테스트 0개도 pytest는 '실패 없음'입니다)
    #   ② backups_dir의 *.dump를 수정 시각 순으로 정렬해 가장 최근 것을 봅니다.
    #      없으면 'NO_BACKUP', 크기가 0이면 f'EMPTY_BACKUP({이름})', (now 또는 time.time()) - mtime > max_backup_age_sec면 f'STALE_BACKUP({이름},{초}s)'
    #   ③ 걸린 이유를 모두 reasons에 넣습니다(첫 번째에서 멈추지 않습니다).
    #   반환: {'verdict': 'DEPLOY_BLOCK' 또는 'DEPLOY_OK', 'reasons', 'smoke', 'latest_backup': 파일 이름 또는 None}
    raise NotImplementedError("S7 · deploy_gate 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S5. 보안 그룹 · 예산 알람 점검 (AWS에 실제로 접속하지 않습니다 — 설정 파일만 읽습니다)
# ---------------------------------------------------------------------------
PUBLIC = ("0.0.0.0/0", "::/0")
PUBLIC_OK_PORTS = {80, 443}


def audit_security_group(rules: list[dict]) -> list[str]:
    """인바운드 규칙 목록에서 위험한 것을 찾아 코드 목록으로 돌려줍니다. 빈 목록이면 통과.

    규칙 모양: {"port": 22, "cidr": "203.0.113.7/32", "description": "..."}
    """
    # TODO(S5): 규칙마다: cidr가 PUBLIC(전체 공개)인데 포트가 PUBLIC_OK_PORTS(80·443)가 아니면 f'PUBLIC_PORT:{port}'
    #            포트 22인데 cidr가 '/32'로 끝나지 않으면 'SSH_NOT_SINGLE_IP'
    #            description이 비었으면 f'NO_DESCRIPTION:{port}'
    #   전체에서: 80·443 중 하나도 열려 있지 않으면 'NO_WEB_PORT'
    #   중복을 없애고 정렬한 목록을 돌려줍니다 — sorted(set(problems))
    raise NotImplementedError("S5 · audit_security_group 을(를) 구현하세요")


def audit_billing_alarm(alarm: dict, max_threshold_usd: float = 20.0) -> list[str]:
    """예산 알람 설정 점검: 한도가 있고, 너무 높지 않고, 알림 받을 곳이 있어야 합니다."""
    # TODO(S5): threshold_usd가 숫자가 아니거나 0 이하면 'NO_THRESHOLD', max_threshold_usd보다 크면 f'THRESHOLD_TOO_HIGH:{값}'
    #   notify가 비었으면 'NO_NOTIFY_TARGET'. 이 순서로 목록에 담습니다.
    raise NotImplementedError("S5 · audit_billing_alarm 을(를) 구현하세요")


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
