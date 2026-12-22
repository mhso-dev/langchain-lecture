#!/usr/bin/env python3
"""2027 한경 × 토스뱅크 LLM 과정 원커맨드 읽기 전용 자가진단 CLI (`scripts/doctor.py`).

절대 원칙
- 100% 읽기 전용(Read-Only): 학생 PC의 파일·환경변수·Docker 컨테이너를 절대 생성·수정·중지·삭제하지 않습니다.
- 시크릿 마스킹: API 키·비밀번호·DB URI 비밀번호 원문은 절대 출력하지 않습니다.
- 크로스 플랫폼 복구 안내: 문제 발견 시 macOS/Linux 명령어와 Windows PowerShell 명령어를 함께 출력합니다.

사용 예:
    uv run python scripts/doctor.py --stage all --offline
    uv run python scripts/doctor.py --stage day1 --json --offline
    uv run python scripts/doctor.py --stage unit08
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import importlib.metadata
import importlib.util
import json
import locale
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import subprocess
import sys
from typing import Any, Literal
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen

Status = Literal["OK", "WARN", "FAIL", "INFO"]

STAGE_ORDER: tuple[str, ...] = (
    "day1",
    "unit02",
    "unit08",
    "unit09",
    "unit10",
    "unit12",
    "appendix",
)

KOREAN_FONT_CANDIDATES: tuple[str, ...] = (
    "AppleGothic",
    "Apple SD Gothic Neo",
    "Malgun Gothic",
    "NanumGothic",
    "UnDotum",
    "Noto Sans CJK KR",
)

CORE_PACKAGES: tuple[str, ...] = ("langchain", "langgraph", "streamlit", "jupyter")

STANDARD_UNIT09_10_PORTS: tuple[tuple[int, str], ...] = (
    (4000, "웹 교재 로컬 미리보기 (http.server)"),
    (8000, "Care Agent FastAPI / DayPilot 로컬 API"),
    (8010, "Unit 09 Model API / Appendix Hardened Care API"),
    (8501, "Streamlit 실습 앱"),
    (9999, "A2A 원격 배송 에이전트 서버"),
    (15432, "공유 PostgreSQL + pgvector"),
)

DAYPILOT_PORTS: tuple[tuple[int, str], ...] = (
    (5173, "DayPilot React/Vite 프론트엔드"),
    (8020, "DayPilot Docker Compose API"),
    (15434, "DayPilot Docker Compose 격리 PostgreSQL DB"),
)

NEO4J_EXPECTED_PASSWORD = "llm_graph_2027"

_PLACEHOLDER_MARKERS: tuple[str, ...] = (
    "replace",
    "your-key",
    "your_key",
    "your-openai",
    "your_openai",
    "change_me",
    "changeme",
    "example",
    "placeholder",
    "dummy",
    "xxxx",
)

_KNOWN_SECRET_PREFIXES: tuple[str, ...] = (
    "sk-proj-",
    "sk-ant-",
    "lsv2_pt_",
    "lsv2_",
    "sk-",
)


@dataclass(frozen=True)
class CheckResult:
    """단일 진단 항목 결과(읽기 전용)."""

    stage: str
    check_id: str
    title: str
    status: Status
    detail: str
    fix_unix: str | None = None
    fix_windows: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)


def get_default_project_root() -> Path:
    """저장소 루트 경로를 반환합니다."""
    return Path(__file__).resolve().parents[1]


def mask_secret(value: str | None) -> str:
    """API 키·비밀번호를 원문 노출 없이 안전하게 마스킹합니다."""
    if value is None:
        return "미설정"
    cleaned = value.strip()
    if not cleaned:
        return "미설정"
    for prefix in _KNOWN_SECRET_PREFIXES:
        if cleaned.startswith(prefix) and len(cleaned) > len(prefix) + 4:
            return f"{prefix}**** (길이 {len(cleaned)})"
    return f"설정됨(길이 {len(cleaned)})"


def is_placeholder_secret(value: str | None) -> bool:
    """예시 플레이스홀더(replace / your-key 등)가 남아 있는지 검사합니다."""
    if value is None:
        return True
    cleaned = value.strip()
    if not cleaned:
        return True
    lower = cleaned.lower()
    return any(marker in lower for marker in _PLACEHOLDER_MARKERS)


def mask_postgres_uri(uri: str | None) -> str:
    """PostgreSQL 접속 URI에서 비밀번호 부분만 ``****``로 마스킹합니다."""
    if uri is None or not uri.strip():
        return "미설정"
    raw = uri.strip()
    try:
        parsed = urlsplit(raw)
        if parsed.scheme and parsed.netloc and "@" in parsed.netloc:
            userinfo, hostinfo = parsed.netloc.rsplit("@", 1)
            if ":" in userinfo:
                user, _password = userinfo.split(":", 1)
                masked_netloc = f"{user}:****@{hostinfo}"
            else:
                masked_netloc = parsed.netloc
            return urlunsplit((parsed.scheme, masked_netloc, parsed.path, parsed.query, parsed.fragment))
    except Exception:
        pass
    return re.sub(r"://([^:@/]+):([^@/]+)@", r"://\1:****@", raw)


def read_dotenv_readonly(env_path: Path) -> dict[str, str]:
    """``.env`` 파일을 ``os.environ`` 변경 없이 읽기 전용으로 파싱합니다."""
    values: dict[str, str] = {}
    if not env_path.is_file():
        return values
    try:
        text = env_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return values
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        elif " #" in val:
            val = val.split(" #", 1)[0].strip()
        if key:
            values[key] = val
    return values


def _run_readonly_cmd(argv: list[str], *, timeout: float = 4.0) -> tuple[int | None, str, str]:
    """읽기 전용 외부 CLI 명령을 짧은 타임아웃으로 실행합니다."""
    if not argv or shutil.which(argv[0]) is None:
        return None, "", f"명령을 찾을 수 없음: {argv[0] if argv else ''}"
    try:
        proc = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except subprocess.TimeoutExpired:
        return -1, "", f"타임아웃({timeout:.0f}s)"
    except OSError as exc:
        return None, "", str(exc)


def _is_port_listening(port: int, host: str = "127.0.0.1", timeout: float = 0.25) -> bool:
    """로컬 TCP 포트가 현재 리스닝 중인지 읽기 전용으로 확인합니다."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _detect_korean_matplotlib_font() -> tuple[str | None, bool]:
    """Matplotlib 설치 여부와 한글 폰트 감지 결과를 읽기 전용으로 반환합니다."""
    try:
        from matplotlib import font_manager
    except Exception:
        return None, False

    installed: dict[str, str] = {}
    try:
        for entry in font_manager.fontManager.ttflist:
            name = getattr(entry, "name", None)
            if isinstance(name, str) and name.strip():
                installed.setdefault(name.strip().lower(), name.strip())
    except Exception:
        return None, True

    for candidate in KOREAN_FONT_CANDIDATES:
        matched = installed.get(candidate.lower())
        if matched:
            return matched, True
    return None, True


def _check_openai_key_live(api_key: str, *, timeout: float = 4.0) -> tuple[Status, str]:
    """비용 $0 방식(`GET /v1/models`)으로 OpenAI API 키 인증 유효성만 점검합니다."""
    req = Request(
        "https://api.openai.com/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
        method="GET",
    )
    try:
        with urlopen(req, timeout=timeout) as resp:
            if 200 <= resp.status < 300:
                return "OK", "OpenAI /v1/models 인증 확인 완료 (비용 $0)"
            return "WARN", f"OpenAI /v1/models 응답 코드 {resp.status}"
    except HTTPError as exc:
        if exc.code == 401:
            return "FAIL", "OpenAI API 키 인증 실패(HTTP 401) — 키 오타 또는 폐기 여부를 확인하세요."
        if exc.code == 429:
            return "WARN", "OpenAI API 응답 HTTP 429(요청 한도/크레딧 점검 필요)"
        return "WARN", f"OpenAI API HTTP 오류({exc.code})"
    except (URLError, TimeoutError, OSError) as exc:
        return "WARN", f"네트워크 연결 확인 불가({exc.__class__.__name__}) — 방화벽/프록시 또는 --offline 모드를 확인하세요."


def _parse_semver(raw: str) -> tuple[int, int, int] | None:
    """`v22.14.0` 또는 `20.19.1` 문자열에서 `(major, minor, patch)`를 추출합니다."""
    match = re.search(r"(\d+)\.(\d+)\.(\d+)", raw)
    if not match:
        return None
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def _list_docker_containers() -> tuple[bool, list[dict[str, str]]]:
    """`docker ps`로 실행 중인 컨테이너 목록을 읽기 전용으로 조회합니다."""
    rc, out, _err = _run_readonly_cmd(
        ["docker", "ps", "--format", "{{.Names}}\t{{.Image}}\t{{.Ports}}"],
        timeout=4.0,
    )
    if rc != 0:
        return False, []
    containers: list[dict[str, str]] = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 3:
            containers.append({"name": parts[0].strip(), "image": parts[1].strip(), "ports": parts[2].strip()})
    return True, containers


def _containers_using_port(containers: list[dict[str, str]], port: int) -> list[str]:
    pattern = re.compile(rf":{port}->")
    return [c["name"] for c in containers if pattern.search(c.get("ports", ""))]


def _check_day1(project_root: Path) -> list[CheckResult]:
    results: list[CheckResult] = []

    # 1. Python >= 3.12
    ver = sys.version_info
    py_ver_str = f"{ver.major}.{ver.minor}.{ver.micro}"
    if (ver.major, ver.minor) >= (3, 12):
        results.append(
            CheckResult(
                stage="day1",
                check_id="day1.python",
                title="Python 버전 (>= 3.12)",
                status="OK",
                detail=f"Python {py_ver_str} ({sys.executable})",
                meta={"version": py_ver_str},
            )
        )
    else:
        results.append(
            CheckResult(
                stage="day1",
                check_id="day1.python",
                title="Python 버전 (>= 3.12)",
                status="FAIL",
                detail=f"현재 Python {py_ver_str} — 과정 표준은 Python 3.12 이상입니다.",
                fix_unix="uv python install 3.12 && uv sync",
                fix_windows="uv python install 3.12; uv sync",
                meta={"version": py_ver_str},
            )
        )

    # 2. .venv 경로
    venv_dir = project_root / ".venv"
    in_venv = Path(sys.prefix).resolve() == venv_dir.resolve() if venv_dir.exists() else False
    if venv_dir.is_dir():
        venv_status: Status = "OK" if in_venv else "INFO"
        venv_detail = (
            f".venv 확인 및 활성화됨 ({venv_dir})"
            if in_venv
            else f".venv 존재 ({venv_dir}) — 현재 인터프리터는 {sys.prefix} (uv run 사용 권장)"
        )
        results.append(
            CheckResult(
                stage="day1",
                check_id="day1.venv",
                title="가상환경(.venv) 경로",
                status=venv_status,
                detail=venv_detail,
                fix_unix=None if in_venv else "uv run python scripts/doctor.py --stage day1 --offline",
                fix_windows=None if in_venv else "uv run python scripts/doctor.py --stage day1 --offline",
                meta={"venv_exists": True, "in_project_venv": in_venv},
            )
        )
    else:
        results.append(
            CheckResult(
                stage="day1",
                check_id="day1.venv",
                title="가상환경(.venv) 경로",
                status="WARN",
                detail=f"저장소 루트에 .venv 폴더가 없습니다 ({venv_dir}).",
                fix_unix="uv sync",
                fix_windows="uv sync",
                meta={"venv_exists": False, "in_project_venv": False},
            )
        )

    # 3. Git 설치 및 user.name / user.email
    git_rc, git_ver, _ = _run_readonly_cmd(["git", "--version"])
    if git_rc != 0:
        results.append(
            CheckResult(
                stage="day1",
                check_id="day1.git",
                title="Git 설치 및 사용자 설정",
                status="FAIL",
                detail="git 명령을 찾을 수 없습니다.",
                fix_unix="xcode-select --install   # 또는 brew install git / sudo apt install git",
                fix_windows="winget install --id Git.Git -e --source winget",
            )
        )
    else:
        _, git_name, _ = _run_readonly_cmd(["git", "config", "--get", "user.name"])
        _, git_email, _ = _run_readonly_cmd(["git", "config", "--get", "user.email"])
        if git_name and git_email:
            results.append(
                CheckResult(
                    stage="day1",
                    check_id="day1.git",
                    title="Git 설치 및 사용자 설정",
                    status="OK",
                    detail=f"{git_ver} · user.name/user.email 설정 완료",
                    meta={"git_version": git_ver, "has_user_name": True, "has_user_email": True},
                )
            )
        else:
            missing_cfg = [k for k, v in (("user.name", git_name), ("user.email", git_email)) if not v]
            results.append(
                CheckResult(
                    stage="day1",
                    check_id="day1.git",
                    title="Git 설치 및 사용자 설정",
                    status="WARN",
                    detail=f"{git_ver} 설치됨 · 미설정 항목: {', '.join(missing_cfg)}",
                    fix_unix='git config --global user.name "홍길동" && git config --global user.email "you@example.com"',
                    fix_windows='git config --global user.name "홍길동"; git config --global user.email "you@example.com"',
                    meta={"git_version": git_ver, "missing": missing_cfg},
                )
            )

    # 4. UTF-8 인코딩 / 한글 로케일
    stdout_enc = (getattr(sys.stdout, "encoding", None) or "").lower()
    pref_enc = (locale.getpreferredencoding(False) or "").lower()
    lang_env = os.environ.get("LC_ALL") or os.environ.get("LANG") or ""
    utf8_ok = "utf" in stdout_enc or "utf" in pref_enc
    results.append(
        CheckResult(
            stage="day1",
            check_id="day1.locale_utf8",
            title="UTF-8 인코딩 및 한글 로케일",
            status="OK" if utf8_ok else "WARN",
            detail=(
                f"stdout={stdout_enc or 'unknown'}, preferred={pref_enc or 'unknown'}, "
                f"LANG={lang_env or '(미지정)'}"
            ),
            fix_unix=None if utf8_ok else 'export LANG=ko_KR.UTF-8 PYTHONUTF8=1',
            fix_windows=None if utf8_ok else "$env:PYTHONUTF8='1'; [Console]::OutputEncoding = [System.Text.Encoding]::UTF8",
            meta={"stdout_encoding": stdout_enc, "preferred_encoding": pref_enc, "lang": lang_env},
        )
    )

    # 5. 필수 패키지 import 가능 여부
    missing_pkgs: list[str] = []
    versions: dict[str, str] = {}
    for pkg in CORE_PACKAGES:
        if importlib.util.find_spec(pkg) is None:
            missing_pkgs.append(pkg)
        else:
            try:
                versions[pkg] = importlib.metadata.version(pkg)
            except importlib.metadata.PackageNotFoundError:
                versions[pkg] = "installed"
    if not missing_pkgs:
        ver_summary = ", ".join(f"{k}=={v}" for k, v in versions.items())
        results.append(
            CheckResult(
                stage="day1",
                check_id="day1.packages",
                title="핵심 패키지(langchain · langgraph · streamlit · jupyter)",
                status="OK",
                detail=f"전부 import 가능 ({ver_summary})",
                meta={"versions": versions},
            )
        )
    else:
        results.append(
            CheckResult(
                stage="day1",
                check_id="day1.packages",
                title="핵심 패키지(langchain · langgraph · streamlit · jupyter)",
                status="FAIL",
                detail=f"누락된 패키지: {', '.join(missing_pkgs)}",
                fix_unix="uv sync",
                fix_windows="uv sync",
                meta={"missing": missing_pkgs, "versions": versions},
            )
        )

    # 6. 한글 Matplotlib 폰트 감지 여부
    font_name, mpl_ok = _detect_korean_matplotlib_font()
    if font_name:
        results.append(
            CheckResult(
                stage="day1",
                check_id="day1.korean_font",
                title="한글 Matplotlib 폰트 감지",
                status="OK",
                detail=f"감지된 한글 폰트: {font_name} (노트북에서 setup_korean_matplotlib() 사용 가능)",
                meta={"font": font_name},
            )
        )
    else:
        results.append(
            CheckResult(
                stage="day1",
                check_id="day1.korean_font",
                title="한글 Matplotlib 폰트 감지",
                status="WARN",
                detail=(
                    "설치된 표준 한글 폰트를 찾지 못했습니다(차트 한글이 네모로 보일 수 있음)."
                    if mpl_ok
                    else "matplotlib이 설치되어 있지 않습니다."
                ),
                fix_unix="sudo apt-get install -y fonts-nanum   # macOS는 기본 AppleGothic 내장",
                fix_windows="Windows 기본 맑은 고딕(Malgun Gothic) 확인 또는 제어판 > 글꼴에서 설치",
                meta={"font": None, "matplotlib_installed": mpl_ok},
            )
        )

    return results


def _check_unit02(project_root: Path, *, offline: bool) -> list[CheckResult]:
    results: list[CheckResult] = []
    env_path = project_root / ".env"
    dotenv_map = read_dotenv_readonly(env_path)

    # 1. .env 파일 존재 여부
    if env_path.is_file():
        results.append(
            CheckResult(
                stage="unit02",
                check_id="unit02.dotenv",
                title="루트 .env 파일 존재 여부",
                status="OK",
                detail=f".env 파일 확인 완료 ({env_path.name}, 키 {len(dotenv_map)}개 정의)",
                meta={"exists": True, "key_count": len(dotenv_map)},
            )
        )
    else:
        results.append(
            CheckResult(
                stage="unit02",
                check_id="unit02.dotenv",
                title="루트 .env 파일 존재 여부",
                status="WARN",
                detail=".env 파일이 없습니다. Unit 02(8일차)부터 API 키 저장을 위해 .env.example을 복사해 사용합니다.",
                fix_unix="cp .env.example .env",
                fix_windows="Copy-Item .env.example .env",
                meta={"exists": False},
            )
        )

    # 2. OPENAI_API_KEY 설정 여부 & 플레이스홀더 검사 (절대 원문 출력 금지)
    raw_key = dotenv_map.get("OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY") or ""
    source = ".env" if dotenv_map.get("OPENAI_API_KEY") else ("환경변수" if os.environ.get("OPENAI_API_KEY") else "없음")
    masked = mask_secret(raw_key)
    replay_hint = (
        "API 키 없이도 오프라인/REPLAY 모드로 학습 가능: Unit 01 전체 · Unit 07-00b/15b(EDU_MOCK) · "
        "Unit 08 PostgreSQL · Unit 10B-03($0 결정론 테스트) · Unit 12 DayPilot(deterministic 모드)."
    )

    if not raw_key.strip():
        results.append(
            CheckResult(
                stage="unit02",
                check_id="unit02.openai_key",
                title="OPENAI_API_KEY 설정 및 플레이스홀더 점검",
                status="WARN",
                detail=f"OPENAI_API_KEY가 미설정 상태입니다. {replay_hint}",
                fix_unix='cp .env.example .env && $EDITOR .env   # OPENAI_API_KEY="sk-proj-..." 입력',
                fix_windows='Copy-Item .env.example .env; notepad .env   # OPENAI_API_KEY="sk-proj-..." 입력',
                meta={"configured": False, "placeholder": True, "masked": masked, "offline": offline},
            )
        )
    elif is_placeholder_secret(raw_key):
        results.append(
            CheckResult(
                stage="unit02",
                check_id="unit02.openai_key",
                title="OPENAI_API_KEY 설정 및 플레이스홀더 점검",
                status="WARN",
                detail=f"예시 플레이스홀더가 남아 있습니다({masked}, 출처={source}). 실제 키로 교체하세요. {replay_hint}",
                fix_unix='nano .env   # OPENAI_API_KEY 예시 문자열을 본인 OpenAI 키로 교체',
                fix_windows='notepad .env   # OPENAI_API_KEY 예시 문자열을 본인 OpenAI 키로 교체',
                meta={"configured": False, "placeholder": True, "masked": masked, "offline": offline},
            )
        )
    else:
        key_format_ok = raw_key.strip().startswith("sk-") and len(raw_key.strip()) >= 20
        if offline:
            results.append(
                CheckResult(
                    stage="unit02",
                    check_id="unit02.openai_key",
                    title="OPENAI_API_KEY 설정 및 형식 점검 (--offline)",
                    status="OK" if key_format_ok else "WARN",
                    detail=(
                        f"설정됨: {masked} (출처={source}, --offline으로 원격 인증 생략)"
                        if key_format_ok
                        else f"키 형식이 일반 sk-... 패턴과 다릅니다: {masked} (출처={source})"
                    ),
                    fix_unix=None if key_format_ok else "nano .env   # OpenAI 플랫폼에서 발급한 sk-... 키 확인",
                    fix_windows=None if key_format_ok else "notepad .env   # OpenAI 플랫폼에서 발급한 sk-... 키 확인",
                    meta={"configured": True, "placeholder": False, "masked": masked, "offline": True},
                )
            )
        else:
            live_status, live_msg = _check_openai_key_live(raw_key.strip())
            results.append(
                CheckResult(
                    stage="unit02",
                    check_id="unit02.openai_key",
                    title="OPENAI_API_KEY 설정 및 $0 인증 점검",
                    status=live_status,
                    detail=f"{masked} (출처={source}) · {live_msg}",
                    fix_unix=None if live_status == "OK" else "nano .env   # 유효한 OPENAI_API_KEY 확인",
                    fix_windows=None if live_status == "OK" else "notepad .env   # 유효한 OPENAI_API_KEY 확인",
                    meta={"configured": True, "placeholder": False, "masked": masked, "offline": False},
                )
            )

    return results


def _check_unit08(project_root: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    dotenv_map = read_dotenv_readonly(project_root / ".env")

    # 1. Docker CLI / 데몬 응답 여부
    ver_rc, ver_out, _ = _run_readonly_cmd(["docker", "--version"])
    docker_running = False
    containers: list[dict[str, str]] = []
    if ver_rc != 0:
        results.append(
            CheckResult(
                stage="unit08",
                check_id="unit08.docker",
                title="Docker CLI 및 데몬 상태",
                status="WARN",
                detail="Docker CLI가 설치되어 있지 않습니다(Unit 01~07은 Docker 불필요, Unit 08·66일차부터 필요).",
                fix_unix="brew install --cask docker   # 설치 후 Docker Desktop 실행",
                fix_windows="winget install --id Docker.DockerDesktop -e   # 설치 후 Docker Desktop 실행",
                meta={"docker_cli": False, "docker_daemon": False},
            )
        )
    else:
        info_rc, _, info_err = _run_readonly_cmd(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=4.0)
        if info_rc == 0:
            docker_running = True
            _, containers = _list_docker_containers()
            results.append(
                CheckResult(
                    stage="unit08",
                    check_id="unit08.docker",
                    title="Docker CLI 및 데몬 상태",
                    status="OK",
                    detail=f"{ver_out} · Docker 데몬 정상 응답 (실행 중 컨테이너 {len(containers)}개)",
                    meta={"docker_cli": True, "docker_daemon": True, "running_containers": len(containers)},
                )
            )
        else:
            results.append(
                CheckResult(
                    stage="unit08",
                    check_id="unit08.docker",
                    title="Docker CLI 및 데몬 상태",
                    status="WARN",
                    detail=f"{ver_out} 설치됨 · Docker 데몬이 실행 중이지 않습니다({info_err or '응답 없음'}).",
                    fix_unix="open -a Docker   # macOS Docker Desktop 실행 (Linux: sudo systemctl start docker)",
                    fix_windows='Start-Process "C:\\Program Files\\Docker\\Docker\\Docker Desktop.exe"',
                    meta={"docker_cli": True, "docker_daemon": False},
                )
            )

    # 2. 포트 15432 리스닝 상태 및 점유 컨테이너 식별
    p15432_open = _is_port_listening(15432)
    owners = _containers_using_port(containers, 15432) if docker_running else []
    if p15432_open:
        if "hk-toss-pgvector" in owners:
            owner_note = "점유 컨테이너: hk-toss-pgvector (Unit 08~11 표준 공유 DB)"
        elif "care-pgvector-db" in owners:
            owner_note = "점유 컨테이너: care-pgvector-db (Unit 10 Docker Compose DB — Unit 08~09와 동일 포트 공유)"
        elif owners:
            owner_note = f"점유 컨테이너: {', '.join(owners)}"
        else:
            owner_note = "호스트 포트 15432 리스닝 중 (로컬 프로세스 또는 Docker 미식별)"
        results.append(
            CheckResult(
                stage="unit08",
                check_id="unit08.port_15432",
                title="PostgreSQL 포트 15432 상태 및 점유 컨테이너",
                status="OK",
                detail=f"127.0.0.1:15432 연결 가능 · {owner_note}",
                meta={"listening": True, "containers": owners},
            )
        )
    else:
        results.append(
            CheckResult(
                stage="unit08",
                check_id="unit08.port_15432",
                title="PostgreSQL 포트 15432 상태 및 점유 컨테이너",
                status="WARN",
                detail="127.0.0.1:15432가 리스닝 중이 아닙니다(Unit 08·66일차 진입 시 pgvector 컨테이너 기동 필요).",
                fix_unix=(
                    "docker run -d --name hk-toss-pgvector "
                    "-e POSTGRES_USER=llm_student -e POSTGRES_PASSWORD=llm_pass_local "
                    "-e POSTGRES_DB=tossbank_llm -p 127.0.0.1:15432:5432 pgvector/pgvector:pg16"
                ),
                fix_windows=(
                    "docker run -d --name hk-toss-pgvector "
                    "-e POSTGRES_USER=llm_student -e POSTGRES_PASSWORD=llm_pass_local "
                    "-e POSTGRES_DB=tossbank_llm -p 127.0.0.1:15432:5432 pgvector/pgvector:pg16"
                ),
                meta={"listening": False, "containers": owners},
            )
        )

    # 3. COURSE_POSTGRES_URI 형식 점검 (비밀번호 마스킹)
    raw_uri = os.environ.get("COURSE_POSTGRES_URI") or dotenv_map.get("COURSE_POSTGRES_URI") or ""
    masked_uri = mask_postgres_uri(raw_uri)
    if not raw_uri.strip():
        results.append(
            CheckResult(
                stage="unit08",
                check_id="unit08.postgres_uri",
                title="COURSE_POSTGRES_URI 형식 점검",
                status="INFO",
                detail="COURSE_POSTGRES_URI 미지정 — 코드 기본값(127.0.0.1:15432/tossbank_llm)으로 동작합니다.",
                fix_unix='export COURSE_POSTGRES_URI="postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm"',
                fix_windows='$env:COURSE_POSTGRES_URI="postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm"',
                meta={"configured": False, "masked_uri": masked_uri},
            )
        )
    else:
        parsed = urlsplit(raw_uri.strip())
        valid_scheme = parsed.scheme in ("postgresql", "postgres", "postgresql+psycopg")
        valid_parts = bool(valid_scheme and parsed.hostname and parsed.path.strip("/"))
        results.append(
            CheckResult(
                stage="unit08",
                check_id="unit08.postgres_uri",
                title="COURSE_POSTGRES_URI 형식 점검",
                status="OK" if valid_parts else "FAIL",
                detail=(
                    f"형식 정상: {masked_uri}"
                    if valid_parts
                    else f"URI 형식이 올바르지 않습니다: {masked_uri} (postgresql://user:pass@host:port/db 형식 필요)"
                ),
                fix_unix=None
                if valid_parts
                else 'export COURSE_POSTGRES_URI="postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm"',
                fix_windows=None
                if valid_parts
                else '$env:COURSE_POSTGRES_URI="postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm"',
                meta={"configured": True, "valid": valid_parts, "masked_uri": masked_uri},
            )
        )

    return results


def _build_port_matrix_check(stage: str) -> CheckResult:
    port_states: dict[str, dict[str, Any]] = {}
    in_use_labels: list[str] = []
    free_ports: list[str] = []
    for port, label in STANDARD_UNIT09_10_PORTS:
        listening = _is_port_listening(port)
        port_states[str(port)] = {"service": label, "listening": listening}
        if listening:
            in_use_labels.append(f"{port}({label.split()[0]})")
        else:
            free_ports.append(str(port))

    detail = (
        f"사용 중: {', '.join(in_use_labels) if in_use_labels else '없음'} | "
        f"비어 있음: {', '.join(free_ports) if free_ports else '없음'}"
    )
    return CheckResult(
        stage=stage,
        check_id=f"{stage}.port_matrix",
        title="표준 포트 매트릭스 (4000 · 8000 · 8010 · 8501 · 9999 · 15432)",
        status="OK",
        detail=detail,
        fix_unix="lsof -i :4000 -i :8000 -i :8010 -i :8501 -i :9999 -i :15432   # 점유 프로세스 확인",
        fix_windows="Get-NetTCPConnection -LocalPort 4000,8000,8010,8501,9999,15432 -ErrorAction SilentlyContinue",
        meta={"ports": port_states},
    )


def _check_unit09() -> list[CheckResult]:
    return [_build_port_matrix_check("unit09")]


def _check_unit10(project_root: Path) -> list[CheckResult]:
    results: list[CheckResult] = [_build_port_matrix_check("unit10")]
    deploy_dir = project_root / "deploy" / "unit-10"
    deploy_env = deploy_dir / ".env"

    if not deploy_env.is_file():
        results.append(
            CheckResult(
                stage="unit10",
                check_id="unit10.deploy_env",
                title="deploy/unit-10/.env 배포 환경파일 점검",
                status="WARN",
                detail="deploy/unit-10/.env 파일이 없습니다(Unit 10·74일차 Docker Compose 배포 실습 시 생성).",
                fix_unix="cp deploy/unit-10/.env.example deploy/unit-10/.env",
                fix_windows="Copy-Item deploy/unit-10/.env.example deploy/unit-10/.env",
                meta={"exists": False},
            )
        )
    else:
        env_map = read_dotenv_readonly(deploy_env)
        required_keys = ("POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB", "OPENAI_API_KEY")
        missing = [k for k in required_keys if not env_map.get(k, "").strip()]
        placeholders = [k for k in ("POSTGRES_PASSWORD", "OPENAI_API_KEY") if env_map.get(k) and is_placeholder_secret(env_map.get(k))]
        masked_summary = {
            "POSTGRES_USER": env_map.get("POSTGRES_USER", "미설정"),
            "POSTGRES_PASSWORD": mask_secret(env_map.get("POSTGRES_PASSWORD")),
            "POSTGRES_DB": env_map.get("POSTGRES_DB", "미설정"),
            "OPENAI_API_KEY": mask_secret(env_map.get("OPENAI_API_KEY")),
        }
        if missing or placeholders:
            issues = []
            if missing:
                issues.append(f"누락: {', '.join(missing)}")
            if placeholders:
                issues.append(f"예시값 잔존: {', '.join(placeholders)}")
            results.append(
                CheckResult(
                    stage="unit10",
                    check_id="unit10.deploy_env",
                    title="deploy/unit-10/.env 배포 환경파일 점검",
                    status="WARN",
                    detail=f"deploy/unit-10/.env 보완 필요 ({' / '.join(issues)})",
                    fix_unix="nano deploy/unit-10/.env   # 비밀번호·API 키를 실제 값으로 교체",
                    fix_windows="notepad deploy/unit-10/.env   # 비밀번호·API 키를 실제 값으로 교체",
                    meta={"exists": True, "missing": missing, "placeholders": placeholders, "masked": masked_summary},
                )
            )
        else:
            results.append(
                CheckResult(
                    stage="unit10",
                    check_id="unit10.deploy_env",
                    title="deploy/unit-10/.env 배포 환경파일 점검",
                    status="OK",
                    detail=(
                        f"필수 키 확인 완료 (POSTGRES_PASSWORD={masked_summary['POSTGRES_PASSWORD']}, "
                        f"OPENAI_API_KEY={masked_summary['OPENAI_API_KEY']})"
                    ),
                    meta={"exists": True, "masked": masked_summary},
                )
            )

    return results


def _check_unit12() -> list[CheckResult]:
    results: list[CheckResult] = []

    # 1. Node.js (>= 20.19 권장)
    node_rc, node_out, _ = _run_readonly_cmd(["node", "-v"])
    if node_rc != 0:
        results.append(
            CheckResult(
                stage="unit12",
                check_id="unit12.node",
                title="Node.js 버전 (>= 20.19 권장)",
                status="WARN",
                detail="node 명령을 찾을 수 없습니다(Unit 12 DayPilot React 프론트엔드 실습 시 필요).",
                fix_unix="brew install node@22   # 또는 https://nodejs.org 에서 LTS 설치",
                fix_windows="winget install --id OpenJS.NodeJS.LTS -e",
                meta={"installed": False},
            )
        )
    else:
        parsed = _parse_semver(node_out)
        ok_ver = parsed is not None and parsed >= (20, 19, 0)
        results.append(
            CheckResult(
                stage="unit12",
                check_id="unit12.node",
                title="Node.js 버전 (>= 20.19 권장)",
                status="OK" if ok_ver else "WARN",
                detail=(
                    f"Node.js {node_out} (Vite/React 19 권장 버전 충족)"
                    if ok_ver
                    else f"Node.js {node_out} — DayPilot Vite 프론트엔드는 v20.19+ (또는 v22 LTS) 권장"
                ),
                fix_unix=None if ok_ver else "brew install node@22   # 또는 nvm install 22",
                fix_windows=None if ok_ver else "winget install --id OpenJS.NodeJS.LTS -e",
                meta={"installed": True, "version": node_out, "meets_recommended": ok_ver},
            )
        )

    # 2. npm
    npm_rc, npm_out, _ = _run_readonly_cmd(["npm", "-v"])
    results.append(
        CheckResult(
            stage="unit12",
            check_id="unit12.npm",
            title="npm CLI 상태",
            status="OK" if npm_rc == 0 else "WARN",
            detail=f"npm v{npm_out}" if npm_rc == 0 else "npm 명령을 찾을 수 없습니다.",
            fix_unix=None if npm_rc == 0 else "brew install node@22",
            fix_windows=None if npm_rc == 0 else "winget install --id OpenJS.NodeJS.LTS -e",
            meta={"installed": npm_rc == 0, "version": npm_out if npm_rc == 0 else None},
        )
    )

    # 3. DayPilot 포트 (5173, 8020, 15434)
    dp_states: dict[str, dict[str, Any]] = {}
    in_use: list[str] = []
    free: list[str] = []
    for port, label in DAYPILOT_PORTS:
        listening = _is_port_listening(port)
        dp_states[str(port)] = {"service": label, "listening": listening}
        if listening:
            in_use.append(f"{port}({label.split()[1]})")
        else:
            free.append(str(port))

    results.append(
        CheckResult(
            stage="unit12",
            check_id="unit12.daypilot_ports",
            title="DayPilot 포트 상태 (5173 프론트 · 8020 Compose API · 15434 Compose DB)",
            status="OK",
            detail=(
                f"사용 중: {', '.join(in_use) if in_use else '없음'} | "
                f"비어 있음: {', '.join(free) if free else '없음'} "
                "(Compose 8020/15434는 기존 Care Agent 8000 · pgvector 15432와 충돌 없이 공존)"
            ),
            fix_unix="lsof -i :5173 -i :8020 -i :15434",
            fix_windows="Get-NetTCPConnection -LocalPort 5173,8020,15434 -ErrorAction SilentlyContinue",
            meta={"ports": dp_states},
        )
    )

    return results


def _check_appendix(project_root: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    appendix_venv = project_root / "appendix" / ".venv"

    # 1. appendix/.venv 존재 여부
    if appendix_venv.is_dir():
        results.append(
            CheckResult(
                stage="appendix",
                check_id="appendix.venv",
                title="격리 심화 부록 가상환경 (appendix/.venv)",
                status="OK",
                detail=f"appendix/.venv 확인 완료 ({appendix_venv})",
                meta={"exists": True},
            )
        )
    else:
        results.append(
            CheckResult(
                stage="appendix",
                check_id="appendix.venv",
                title="격리 심화 부록 가상환경 (appendix/.venv)",
                status="WARN",
                detail="appendix/.venv가 없습니다(선택 심화 부록 A-01~14 실행 시에만 필요).",
                fix_unix="cd appendix && uv sync --locked",
                fix_windows="cd appendix; uv sync --locked",
                meta={"exists": False},
            )
        )

    # 2. Neo4j 포트 (7474 HTTP, 7687 Bolt)
    p7474 = _is_port_listening(7474)
    p7687 = _is_port_listening(7687)
    neo4j_up = p7474 and p7687
    results.append(
        CheckResult(
            stage="appendix",
            check_id="appendix.neo4j_ports",
            title="Neo4j 포트 상태 (7474 HTTP · 7687 Bolt)",
            status="OK" if neo4j_up else "INFO",
            detail=(
                "Neo4j 7474(HTTP) · 7687(Bolt) 모두 리스닝 중"
                if neo4j_up
                else f"7474={'리스닝' if p7474 else '미실행'}, 7687={'리스닝' if p7687 else '미실행'} (부록 A-14 GraphRAG 3단계 선택 실습 시 기동)"
            ),
            fix_unix=(
                None
                if neo4j_up
                else "docker run -d --name hk-toss-neo4j -p 127.0.0.1:7474:7474 -p 127.0.0.1:7687:7687 "
                "-e NEO4J_AUTH=neo4j/llm_graph_2027 neo4j:5"
            ),
            fix_windows=(
                None
                if neo4j_up
                else "docker run -d --name hk-toss-neo4j -p 127.0.0.1:7474:7474 -p 127.0.0.1:7687:7687 "
                "-e NEO4J_AUTH=neo4j/llm_graph_2027 neo4j:5"
            ),
            meta={"port_7474": p7474, "port_7687": p7687},
        )
    )

    # 3. .env NEO4J_PASSWORD가 교재 기준(llm_graph_2027)과 일치하는지 점검 (원문 출력 금지!)
    dotenv_map = read_dotenv_readonly(project_root / ".env")
    neo4j_pw = dotenv_map.get("NEO4J_PASSWORD") or os.environ.get("NEO4J_PASSWORD") or ""
    if not neo4j_pw.strip():
        results.append(
            CheckResult(
                stage="appendix",
                check_id="appendix.neo4j_password",
                title=".env NEO4J_PASSWORD 교재 기준 일치 여부",
                status="WARN",
                detail="NEO4J_PASSWORD가 미설정 상태입니다(부록 A-14 실습 시 .env.example 기준값 설정 필요).",
                fix_unix='cp .env.example .env   # NEO4J_PASSWORD 항목을 교재 기준과 일치시키세요',
                fix_windows='Copy-Item .env.example .env   # NEO4J_PASSWORD 항목을 교재 기준과 일치시키세요',
                meta={"configured": False, "matches_course_default": False},
            )
        )
    elif neo4j_pw.strip() == NEO4J_EXPECTED_PASSWORD:
        results.append(
            CheckResult(
                stage="appendix",
                check_id="appendix.neo4j_password",
                title=".env NEO4J_PASSWORD 교재 기준 일치 여부",
                status="OK",
                detail=f"교재 A-14 표준 비밀번호와 일치 ({mask_secret(neo4j_pw)})",
                meta={"configured": True, "matches_course_default": True},
            )
        )
    else:
        results.append(
            CheckResult(
                stage="appendix",
                check_id="appendix.neo4j_password",
                title=".env NEO4J_PASSWORD 교재 기준 일치 여부",
                status="WARN",
                detail=f"설정됨({mask_secret(neo4j_pw)}) — 교재 A-14 기본 Docker 명령 비밀번호와 다릅니다(직접 변경한 경우 docker run의 NEO4J_AUTH도 동일하게 맞추세요).",
                fix_unix="nano .env   # .env.example의 NEO4J_PASSWORD 또는 docker run NEO4J_AUTH와 일치 확인",
                fix_windows="notepad .env   # .env.example의 NEO4J_PASSWORD 또는 docker run NEO4J_AUTH와 일치 확인",
                meta={"configured": True, "matches_course_default": False},
            )
        )

    return results


def run_doctor(
    stage: str = "all",
    *,
    offline: bool = False,
    project_root: Path | None = None,
) -> dict[str, Any]:
    """지정된 stage에 대해 100% 읽기 전용 환경 진단을 실행하고 구조화된 dict 리포트를 반환합니다."""
    if stage != "all" and stage not in STAGE_ORDER:
        raise ValueError(f"지원하지 않는 stage입니다: {stage!r} (허용: all, {', '.join(STAGE_ORDER)})")

    root = (project_root or get_default_project_root()).resolve()
    stages_to_run = list(STAGE_ORDER) if stage == "all" else [stage]

    checks: list[CheckResult] = []
    for st in stages_to_run:
        if st == "day1":
            checks.extend(_check_day1(root))
        elif st == "unit02":
            checks.extend(_check_unit02(root, offline=offline))
        elif st == "unit08":
            checks.extend(_check_unit08(root))
        elif st == "unit09":
            checks.extend(_check_unit09())
        elif st == "unit10":
            checks.extend(_check_unit10(root))
        elif st == "unit12":
            checks.extend(_check_unit12())
        elif st == "appendix":
            checks.extend(_check_appendix(root))

    counts = {"ok": 0, "warn": 0, "fail": 0, "info": 0}
    for chk in checks:
        counts[chk.status.lower()] += 1

    return {
        "read_only": True,
        "stage": stage,
        "offline": offline,
        "platform": platform.system(),
        "python_version": platform.python_version(),
        "project_root": str(root),
        "stages_run": stages_to_run,
        "summary": {**counts, "total": len(checks)},
        "checks": [asdict(c) for c in checks],
    }


_STATUS_ICON: dict[str, str] = {
    "OK": "✅ [OK]  ",
    "WARN": "⚠️ [WARN]",
    "FAIL": "❌ [FAIL]",
    "INFO": "ℹ️ [INFO]",
}


def format_report_text(report: dict[str, Any]) -> str:
    """진단 리포트를 터미널용 사람이 읽기 쉬운 한국어 보고서로 포맷합니다."""
    lines: list[str] = [
        "=" * 74,
        "🩺 한경 × 토스뱅크 LLM 과정 환경 자가진단 (100% 읽기 전용 · Read-Only)",
        f"   Stage: {report['stage']} | Mode: {'OFFLINE' if report['offline'] else 'ONLINE ($0 체크)'} | OS: {report['platform']}",
        "=" * 74,
    ]

    current_stage: str | None = None
    for chk in report["checks"]:
        if chk["stage"] != current_stage:
            current_stage = chk["stage"]
            lines.append(f"\n[{current_stage.upper()}]")
        icon = _STATUS_ICON.get(chk["status"], chk["status"])
        lines.append(f"  {icon} {chk['title']}")
        lines.append(f"            {chk['detail']}")
        if chk["status"] in ("WARN", "FAIL") and (chk.get("fix_unix") or chk.get("fix_windows")):
            if chk.get("fix_unix"):
                lines.append(f"            🍎 macOS/Linux : {chk['fix_unix']}")
            if chk.get("fix_windows"):
                lines.append(f"            🪟 Windows PS  : {chk['fix_windows']}")

    s = report["summary"]
    lines.extend(
        [
            "",
            "-" * 74,
            f"요약: ✅ OK {s['ok']} | ⚠️ WARN {s['warn']} | ❌ FAIL {s['fail']} | ℹ️ INFO {s['info']} (총 {s['total']}개 항목)",
            "※ 본 진단기는 파일·환경변수·Docker 컨테이너를 절대 변경하지 않습니다.",
            "=" * 74,
        ]
    )
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="doctor.py",
        description="한경 × 토스뱅크 LLM 과정 읽기 전용 환경 자가진단 CLI",
    )
    parser.add_argument(
        "--stage",
        choices=("all", *STAGE_ORDER),
        default="all",
        help="진단할 학습 단계 (기본값: all)",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="구조화된 JSON 형식으로 결과 출력",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="외부 네트워크 요청 없이 로컬 설정·형식만 점검",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="FAIL 항목이 1건 이상 있으면 종료 코드 1 반환",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    report = run_doctor(stage=args.stage, offline=args.offline)
    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_report_text(report))
    if args.strict and report["summary"]["fail"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
