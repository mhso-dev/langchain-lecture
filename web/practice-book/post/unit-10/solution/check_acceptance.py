"""Unit 10 별책 미션 · 인수 기준 검사기 (제공 파일 — starter와 solution에 같은 파일이 들어 있습니다)

실행 (저장소 루트에서):
    uv run python web/practice-book/post/unit-10/starter/check_acceptance.py            # 전체 (4~6분)
    uv run python web/practice-book/post/unit-10/starter/check_acceptance.py --stage S3  # 한 단계만

준비물 ① Docker Desktop(또는 Docker Engine + Compose)이 켜져 있어야 합니다.
준비물 ② OPENAI_API_KEY. 컨테이너 안의 API는 실제 OpenAI 모델을 부릅니다. 셸 환경변수나 저장소 루트 .env에 두면
        검사기가 이 프로세스 환경으로만 읽어 docker compose에 넘깁니다. 키가 없으면 스택을 쓰는 단계(S3·S4·S6·S7)는
        시작하지 않고 멈춥니다. 키 값은 화면에도, 검사용 .env 파일에도, 이미지에도 남기지 않습니다.
검사 전용 스택(프로젝트 pb-u10-check · 프록시 18089 · DB 25449)을 따로 띄웠다가 끝나면 볼륨까지 지웁니다.
연습 중인 스택(pb-u10 · 18080 · 25439)과 그 데이터는 건드리지 않습니다.
AWS·GitHub에는 접속하지 않습니다(설정 파일만 읽어 점검합니다). 바깥으로 나가는 요청은 컨테이너의 OpenAI API 호출뿐입니다.
모델의 문장은 실행마다 다를 수 있으므로, 검사는 문장이 아니라 편성표·요청 상태·실제 사용량(usage)을 봅니다.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import httpx  # noqa: E402
import yaml  # noqa: E402

import ops_tools as ops  # noqa: E402

PROJECT, ENV_NAME, VERSION = "pb-u10-check", ".env.check", "check"
DB_PORT, PROXY_PORT = 25449, 18089
BASE = f"http://127.0.0.1:{PROXY_PORT}"
DOCKER_BIN = Path.home() / ".docker" / "bin"  # Docker Desktop이 명령을 여기에만 두는 경우가 있습니다
os.environ["PATH"] = f"{os.environ.get('PATH', '')}:{DOCKER_BIN}"
HAS_KEY = ops.ensure_openai_key(HERE / ".env")  # 없으면 .env에서 한 값만 읽어 이 프로세스 환경에 넣습니다(파일·화면에 쓰지 않음)
ENV = {**os.environ, "COMPOSE_PROJECT_NAME": PROJECT, "ENV_FILE": ENV_NAME, "PYTHON": sys.executable,
       "PYTHONDONTWRITEBYTECODE": "1", "PB_FAULT": ""}
SCHED, MANAGER = {"X-User-Id": "u_sched_taeyang"}, {"X-User-Id": "u_mgr_bora"}
Check = tuple[str, bool, str]
STATE = {"up": False}
USAGE = {"model": "", "model_calls": 0, "input_tokens": 0, "output_tokens": 0, "latency_ms": 0, "embed_calls": 0, "embed_tokens": 0}
STACK_STAGES = {"S3", "S4", "S6", "S7"}
MADE_BACKUPS = ("check-drill", "pre-check2", "pre-check3")
MADE_IMAGES = ("check", "check2", "check3", "check-cache")


# ---------------------------------------------------------------------------
# 도우미
# ---------------------------------------------------------------------------
def run(cmd: list[str], *, env: dict | None = None, cwd: Path = HERE, timeout: int = 420) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), env={**ENV, **(env or {})}, capture_output=True, text=True, timeout=timeout)


def compose(*args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return run(["docker", "compose", "--env-file", ENV_NAME, *args], env=env)


def need_done(rel: str, stage: str) -> str:
    """파일에 그 단계의 TODO 표시가 남아 있으면 '미구현'으로 처리합니다."""
    path = HERE / rel
    if not path.exists():
        raise NotImplementedError(f"{stage} · {rel} 파일을 만드세요")
    text = path.read_text(encoding="utf-8")
    if f"TODO({stage})" in text:
        raise NotImplementedError(f"{stage} · {rel} 의 TODO({stage})를 채우세요")
    return text


def redact(text: str) -> str:
    """화면에 내보내는 글에서 키처럼 보이는 것을 가립니다(만일을 위한 안전망)."""
    key = os.environ.get("OPENAI_API_KEY", "")
    if key:
        text = text.replace(key, "[키 가림]")
    return re.sub(r"sk-[A-Za-z0-9_\-]{8,}", "[키 가림]", text)


def bank_usage() -> None:
    """API를 다시 켜기 직전에 부릅니다. 서버가 켜진 뒤 쌓인 실제 사용량(GET /api/usage)을 합계에 더합니다.

    사용량 계측기는 서버 프로세스 안에 있어서 재시작하면 0부터 다시 셉니다. 그래서 재시작 직전마다 한 번씩 거둡니다.
    """
    try:
        body = httpx.get(f"{BASE}/api/usage", headers=MANAGER, timeout=5).json()
        chat, emb = body["chat"], body["embedding"]
    except (httpx.HTTPError, ValueError, KeyError):
        return
    USAGE["model"] = chat.get("model") or USAGE["model"]
    for key in ("model_calls", "input_tokens", "output_tokens", "latency_ms"):
        USAGE[key] += int(chat.get(key, 0))
    USAGE["embed_calls"] += int(emb.get("calls", 0))
    USAGE["embed_tokens"] += int(emb.get("input_tokens", 0))


def usage_text(usage: dict) -> str:
    return (f"모델 {usage.get('model')} · 호출 {usage.get('model_calls')}회 · 입력 {usage.get('input_tokens')} / 출력 {usage.get('output_tokens')} 토큰 · "
            f"응답 대기 {usage.get('latency_ms', 0) / 1000:.1f}초")


def write_check_env() -> str:
    """검사용 .env. DB 비밀번호만 새로 만들어 적습니다. OPENAI_API_KEY는 여기에 적지 않습니다(프로세스 환경으로만 전달)."""
    password = "chk-" + secrets.token_hex(8)
    (HERE / ENV_NAME).write_text(
        f"POSTGRES_USER=sched\nPOSTGRES_PASSWORD={password}\nPOSTGRES_DB=schedule\nAPP_VERSION={VERSION}\n"
        f"DB_PORT={DB_PORT}\nPROXY_PORT={PROXY_PORT}\n", encoding="utf-8")
    return password


def ensure_stack() -> None:
    """검사용 스택을 한 번만 올립니다(S3 이후 단계가 함께 씁니다)."""
    if STATE["up"]:
        return
    need_done("Dockerfile", "S2")
    need_done("compose.yaml", "S3")
    proc = compose("up", "-d", "--build", "--wait")
    if proc.returncode != 0:
        raise RuntimeError("docker compose up 실패: " + (proc.stderr.strip().splitlines() or ["?"])[-1][:140])
    STATE["up"] = True


def wait_health(timeout: int = 60) -> dict:
    end = time.time() + timeout
    while time.time() < end:
        try:
            res = httpx.get(f"{BASE}/health", timeout=3)
            if res.status_code == 200:
                return res.json()
        except httpx.HTTPError:
            pass
        time.sleep(1)
    return {}


def api() -> httpx.Client:
    return httpx.Client(base_url=BASE, timeout=120)  # 실제 모델 응답을 기다립니다


def frames_of(text: str) -> list[dict]:
    return [json.loads(line[6:]) for line in text.splitlines() if line.startswith("data: ")]


def slot_start(client: httpx.Client, date: str, slot_id: str) -> str:
    rows = client.get("/api/schedule", params={"date": date}, headers=SCHED).json()
    return next((r["start"] for r in rows if r["slot_id"] == slot_id), "?")


def pytest_run(readonly: bool = False) -> dict:
    return ops.run_smoke_tests(BASE, readonly=readonly)


# ---------------------------------------------------------------------------
# S1. 프리플라이트
# ---------------------------------------------------------------------------
def s1() -> list[Check]:
    out: list[Check] = []
    with tempfile.TemporaryDirectory() as tmp:
        good = Path(tmp) / "good.env"
        good.write_text('# 주석\n\nPOSTGRES_USER=sched\nPOSTGRES_PASSWORD="s3cret-long"\nPOSTGRES_DB=schedule\nEMPTY=\n', encoding="utf-8")
        env = ops.load_env_file(good)
        out.append(("load_env_file: 주석·빈 줄을 건너뛰고 따옴표를 벗긴다", env.get("POSTGRES_PASSWORD") == "s3cret-long" and "# 주석" not in env and len(env) == 4,
                    f"{len(env)}개 키"))
        out.append(("load_env_file: 파일이 없으면 빈 dict", ops.load_env_file(Path(tmp) / "none.env") == {}, ""))
        out.append(("missing_env: 없거나 빈 값의 이름을 돌려준다", ops.missing_env({"POSTGRES_USER": "a", "POSTGRES_DB": ""}) == ["POSTGRES_PASSWORD", "POSTGRES_DB"], ""))

        with socket.socket() as busy, socket.socket() as probe:
            busy.bind(("127.0.0.1", 0))
            busy.listen(16)  # 아래에서 이 포트에 여러 번 접속해 봅니다. 대기열이 좁으면 접속이 거절돼 검사가 흔들립니다
            busy_port = busy.getsockname()[1]
            probe.bind(("127.0.0.1", 0))
            free_port = probe.getsockname()[1]
            probe.close()
            out.append(("port_in_use: 듣고 있는 포트는 True, 빈 포트는 False", ops.port_in_use(busy_port) is True and ops.port_in_use(free_port) is False,
                        f"사용 중 {busy_port} · 빈 포트 {free_port}"))
            shell = {"OPENAI_API_KEY": "shell-value"}  # 셸 환경 변수에 키가 있는 상황(검사용 가짜 값)
            ok = ops.preflight(good, (free_port,), shell)
            out.append(("preflight: 값이 갖춰지고 포트가 비어 있으면 통과", ok == {"ok": True, "problems": []}, json.dumps(ok, ensure_ascii=False)))
            nokey = ops.preflight(good, (free_port,), {})
            out.append(("preflight: OPENAI_API_KEY가 파일에도 셸에도 없으면 막는다", nokey == {"ok": False, "problems": ["ENV_MISSING:OPENAI_API_KEY"]},
                        " ".join(nokey["problems"])))
            in_file = Path(tmp) / "with-key.env"
            in_file.write_text(good.read_text(encoding="utf-8") + "OPENAI_API_KEY=file-value\n", encoding="utf-8")
            out.append(("preflight: 키는 .env 파일에만 있어도 된다", ops.preflight(in_file, (free_port,), {})["ok"] is True, ""))
            blocked = ops.preflight(good, (busy_port, free_port), shell)
            out.append(("preflight: 포트를 누가 쓰고 있으면 막는다", not blocked["ok"] and any(p.startswith(f"PORT_IN_USE:{busy_port}") for p in blocked["problems"])
                        and len(blocked["problems"]) == 1, " ".join(blocked["problems"])))
        weak = Path(tmp) / "weak.env"
        weak.write_text("POSTGRES_USER=sched\nPOSTGRES_PASSWORD=change-me-before-use\n", encoding="utf-8")
        got = ops.preflight(weak, (), {"OPENAI_API_KEY": "shell-value"})["problems"]
        out.append(("preflight: 빠진 값과 예시 비밀번호를 함께 알려 준다", got == ["ENV_MISSING:POSTGRES_DB", "WEAK_PASSWORD:POSTGRES_PASSWORD"], " ".join(got)))
        got = ops.preflight(Path(tmp) / "none.env", (), {})["problems"]
        out.append(("preflight: .env가 없으면 그 사실을 먼저 알려 준다", got[:1] == ["ENV_FILE_MISSING:none.env"] and "ENV_MISSING:POSTGRES_USER" in got, " ".join(got)))
    return out


# ---------------------------------------------------------------------------
# S2. Dockerfile
# ---------------------------------------------------------------------------
def s2() -> list[Check]:
    text = need_done("Dockerfile", "S2")
    out: list[Check] = []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]

    def first(prefix: str, contains: str = "") -> int:
        return next((i for i, ln in enumerate(lines) if ln.upper().startswith(prefix) and contains in ln), -1)

    req, pip, app = first("COPY", "requirements.txt"), first("RUN", "pip install"), next(
        (i for i, ln in enumerate(lines) if ln.upper().startswith("COPY") and "requirements.txt" not in ln), -1)
    out.append(("의존성 목록 복사 → 설치 → 소스 복사 순서", 0 <= req < pip < app, f"줄 순서 {req} < {pip} < {app}"))
    user = next((ln.split()[1] for ln in reversed(lines) if ln.upper().startswith("USER ")), "")
    out.append(("root가 아닌 사용자로 실행(USER)", user not in ("", "root", "0"), f"USER {user or '없음'}"))
    out.append(("HEALTHCHECK가 /health를 확인", any(ln.upper().startswith("HEALTHCHECK") for ln in lines) and "/health" in text, ""))
    ignore = (HERE / ".dockerignore").read_text(encoding="utf-8").split() if (HERE / ".dockerignore").exists() else []
    out.append((".dockerignore가 .env와 backups를 이미지에서 뺀다", ".env" in ignore and any(i.startswith("backups") for i in ignore), ""))

    with tempfile.TemporaryDirectory() as tmp:  # 원본을 건드리지 않도록 복사본에서 두 번 빌드합니다
        ctx = Path(tmp) / "ctx"
        shutil.copytree(HERE, ctx, ignore=shutil.ignore_patterns("__pycache__", "backups", ".env*", "*.ipynb"))
        tag = "dalbit-schedule-api:check-cache"
        b1 = run(["docker", "build", "-t", tag, "."], cwd=ctx)
        out.append(("이미지가 실제로 빌드된다", b1.returncode == 0, (b1.stderr.strip().splitlines() or [""])[-1][:90] if b1.returncode else tag))
        if b1.returncode != 0:
            return out
        with (ctx / "app" / "schedule_api.py").open("a", encoding="utf-8") as fh:
            fh.write(f"\n# 소스 한 줄 수정 {time.time_ns()}\n")  # 매번 다른 내용이어야 이전 검사의 캐시에 걸리지 않습니다
        b2 = run(["docker", "build", "--progress=plain", "-t", tag, "."], cwd=ctx)
        log = b2.stderr + b2.stdout
        steps: dict[str, str] = {}
        for ln in log.splitlines():
            parts = ln.split(" ", 2)
            if len(parts) == 3 and parts[0].startswith("#") and parts[1].startswith("["):
                steps[parts[0]] = parts[2]
        cached = {ln.split()[0] for ln in log.splitlines() if ln.strip().endswith(" CACHED")}
        pip_step = next((k for k, v in steps.items() if "pip install" in v), "")
        src_step = next((k for k, v in steps.items() if v.startswith("COPY") and "requirements.txt" not in v), "")
        out.append(("소스만 고친 재빌드에서 pip install 층은 CACHED", bool(pip_step) and pip_step in cached, f"{steps.get(pip_step, '?')[:44]} → {'CACHED' if pip_step in cached else '다시 실행됨'}"))
        out.append(("소스 복사 층은 다시 만들어진다", bool(src_step) and src_step not in cached, steps.get(src_step, "?")[:44]))
        uid = run(["docker", "run", "--rm", "--entrypoint", "id", tag, "-u"]).stdout.strip()
        out.append(("컨테이너 안의 사용자 번호가 0(root)이 아니다", uid.isdigit() and uid != "0", f"uid={uid}"))
        hc = run(["docker", "image", "inspect", tag, "--format", "{{json .Config.Healthcheck}}"]).stdout.strip()
        out.append(("이미지에 헬스체크가 들어 있다", hc not in ("", "null"), hc[:70]))
        has_env = run(["docker", "run", "--rm", "--entrypoint", "sh", tag, "-c", "ls -a | grep -c '^\\.env' || true"]).stdout.strip()
        out.append(("이미지 안에 .env 파일이 없다", has_env == "0", f".env 파일 {has_env}개"))
        baked = run(["docker", "image", "inspect", tag, "--format", "{{json .Config.Env}}"]).stdout + run(["docker", "history", "--no-trunc", tag]).stdout
        out.append(("이미지 설정과 빌드 기록에 OPENAI_API_KEY가 없다(키를 이미지에 굽지 않는다)", "OPENAI_API_KEY" not in baked and not re.search(r"\bsk-[A-Za-z0-9_\-]{20,}", baked), ""))
        lone = run(["docker", "run", "--rm", "-e", "OPENAI_API_KEY=", "--entrypoint", "python", tag, "-c", "import schedule_model as m; m.require_api_key()"])
        out.append(("키 없이 띄운 컨테이너는 require_api_key에서 멈춘다(대체 모델로 넘어가지 않는다)", lone.returncode != 0 and "OPENAI_API_KEY가 없습니다" in lone.stderr,
                    f"종료 코드 {lone.returncode} · RuntimeError: OPENAI_API_KEY가 없습니다…" if lone.returncode else "멈추지 않음"))
    return out


# ---------------------------------------------------------------------------
# S3. Compose · 프록시
# ---------------------------------------------------------------------------
def s3() -> list[Check]:
    raw = need_done("compose.yaml", "S3")
    conf = need_done("nginx/default.conf", "S3")
    password = write_check_env() if not STATE["up"] else ops.load_env_file(HERE / ENV_NAME)["POSTGRES_PASSWORD"]
    out: list[Check] = []
    cfg_proc = compose("config", "--format", "json")
    if cfg_proc.returncode != 0:
        return [("compose.yaml을 읽을 수 있다", False, (cfg_proc.stderr.strip().splitlines() or ["?"])[-1][:120])]
    cfg = json.loads(cfg_proc.stdout)
    svc = cfg.get("services", {})
    out.append(("서비스 세 개: db · api · proxy", {"db", "api", "proxy"} <= set(svc), ", ".join(sorted(svc))))
    if not {"db", "api", "proxy"} <= set(svc):
        return out
    out.append(("api는 바깥으로 포트를 열지 않는다(프록시만 접근)", not svc["api"].get("ports"), ""))
    ports = [(name, p.get("host_ip", ""), p.get("published")) for name, s in svc.items() for p in s.get("ports", [])]
    out.append(("열린 포트는 모두 127.0.0.1에만 묶여 있다", bool(ports) and all(ip == "127.0.0.1" for _, ip, _ in ports),
                " ".join(f"{n}:{ip}:{pub}" for n, ip, pub in ports)))
    vols = [v for v in svc["db"].get("volumes", []) if v.get("type") == "volume" and v.get("target") == "/var/lib/postgresql/data"]
    out.append(("DB 데이터는 이름 붙인 볼륨에 둔다", bool(vols) and bool(cfg.get("volumes")), vols[0]["source"] if vols else "없음"))
    dep = svc["api"].get("depends_on", {}).get("db", {})
    out.append(("api는 db가 healthy가 된 뒤에 시작한다", dep.get("condition") == "service_healthy" and bool(svc["db"].get("healthcheck")), dep.get("condition", "없음")))
    out.append(("비밀번호를 파일에 적지 않고 ${POSTGRES_PASSWORD}로 받는다", "${POSTGRES_PASSWORD}" in raw and password not in raw and "change-me" not in raw, ""))
    out.append(("프록시가 SSE 응답을 모으지 않는다(proxy_buffering off)", "proxy_buffering off" in conf and "proxy_pass http://api:8000" in conf, ""))
    gets_key = sorted(name for name, s in svc.items() if "OPENAI_API_KEY" in (s.get("environment") or {}))  # 이름만 봅니다. 값은 출력하지 않습니다
    out.append(("OPENAI_API_KEY는 ${OPENAI_API_KEY}로 받아 api 컨테이너에만 넘긴다", gets_key == ["api"] and "${OPENAI_API_KEY" in raw and not re.search(r"sk-[A-Za-z0-9]", raw),
                "키를 받는 서비스: " + (", ".join(gets_key) or "없음")))

    ensure_stack()
    health = wait_health()
    out.append(("스택이 올라오고 프록시를 거쳐 /health가 응답한다", health.get("status") == "ok", f"{BASE}/health → version={health.get('version')}"))
    out.append(("컨테이너가 환경변수로 받은 DB에 적재를 마쳤다", (health.get("slots"), health.get("change_requests"), health.get("policy_chunks")) == (24, 8, 6),
                f"slots={health.get('slots')} change_requests={health.get('change_requests')} policy_chunks={health.get('policy_chunks')}"))
    has_key = compose("exec", "-T", "api", "sh", "-c", 'test -n "$OPENAI_API_KEY" && echo KEY_SET').stdout.strip()
    out.append(("api 컨테이너가 키를 환경변수로 받았고 /health가 연결한 모델을 알려 준다", has_key == "KEY_SET" and bool(health.get("model")),
                f"컨테이너 안 OPENAI_API_KEY={'있음(값은 표시하지 않음)' if has_key == 'KEY_SET' else '없음'} · model={health.get('model')}"))
    try:
        used = httpx.get(f"{BASE}/api/usage", headers=MANAGER, timeout=5).json()["embedding"]
    except (httpx.HTTPError, ValueError, KeyError):
        used = {}
    out.append(("규정 조문 적재에 실제 임베딩 API를 썼다", used.get("calls", 0) >= 1 and used.get("input_tokens", 0) > 0,
                f"임베딩 호출 {used.get('calls')}회 · 입력 {used.get('input_tokens')} 토큰 · 응답 대기 {used.get('latency_ms', 0) / 1000:.1f}초"))
    ps = [json.loads(ln) for ln in compose("ps", "--format", "json").stdout.splitlines() if ln.startswith("{")]
    states = {p["Service"]: (p.get("State"), p.get("Health")) for p in ps}
    out.append(("세 컨테이너가 모두 running", all(states.get(s, ("",))[0] == "running" for s in ("db", "api", "proxy")),
                " ".join(f"{s}={states.get(s, ('없음',))[0]}" for s in ("db", "api", "proxy"))))
    try:  # 8000번에서 이 API가 직접 응답하면 실패(다른 프로그램이 8000을 쓰고 있는 것은 상관없습니다)
        direct = httpx.get("http://127.0.0.1:8000/health", timeout=2)
        api_open = direct.status_code == 200 and direct.json().get("version") == health.get("version")
    except (httpx.HTTPError, ValueError):
        api_open = False
    out.append(("API 컨테이너의 8000번은 내 컴퓨터에서 직접 열리지 않는다", not api_open, ""))
    return out


# ---------------------------------------------------------------------------
# S4. 백업 · 사고 · 복구 · 재시작
# ---------------------------------------------------------------------------
def s4() -> list[Check]:
    need_done("scripts/backup.sh", "S4")
    need_done("scripts/restore.sh", "S4")
    ensure_stack()
    out: list[Check] = []
    with api() as client:
        client.post("/api/admin/reset", headers=MANAGER)
        t_auto = client.post("/api/reviews", json={"cr_id": "CR-0408-01"}, headers=SCHED).json()["thread_id"]
        client.post(f"/api/reviews/{t_auto}/stream", headers=SCHED)
        thread = client.post("/api/reviews", json={"cr_id": "CR-0408-02"}, headers=SCHED).json()["thread_id"]
        fr = frames_of(client.post(f"/api/reviews/{thread}/stream", headers=SCHED).text)
        out.append(("준비: 자동 확정 1건 반영, 승인 대기 1건", slot_start(client, "2027-04-10", "BS-0410-02") == "16:00" and fr[-1].get("status") == "interrupted",
                    "BS-0410-02=16:00 · CR-0408-02 승인 대기"))
        used = fr[-1].get("usage") or {}
        out.append(("그 심사는 컨테이너 안에서 실제 모델을 불러 진행됐다", used.get("model_calls", 0) >= 1 and used.get("input_tokens", 0) > 0, usage_text(used)))

        dump = HERE / "backups" / "check-drill.dump"
        b = run(["bash", "scripts/backup.sh", "check-drill"])
        out.append(("backup.sh: 백업 파일을 만들고 BACKUP_OK를 알린다", b.returncode == 0 and "BACKUP_OK" in b.stdout and dump.exists() and dump.stat().st_size > 1000,
                    b.stdout.strip().splitlines()[-1][:80] if b.stdout.strip() else b.stderr.strip()[-80:]))
        bad = run(["bash", "scripts/restore.sh", "backups/no-such.dump"])
        out.append(("restore.sh: 없는 파일을 주면 아무것도 건드리지 않고 실패한다", bad.returncode != 0 and wait_health(20).get("slots") == 24, f"종료 코드 {bad.returncode}"))

        inc = run(["bash", "scripts/incident.sh"])
        h = wait_health(20)
        out.append(("사고: 편성표가 비었다", inc.returncode == 0 and h.get("slots") == 0 and h.get("change_requests") == 0, f"slots={h.get('slots')} change_requests={h.get('change_requests')}"))

        bank_usage()
        r = run(["bash", "scripts/restore.sh", "backups/check-drill.dump"])
        h = wait_health(60)
        out.append(("restore.sh: 복구하고 RESTORE_OK를 알린다", r.returncode == 0 and "RESTORE_OK" in r.stdout,
                    r.stdout.strip().splitlines()[-1][:80] if r.stdout.strip() else r.stderr.strip()[-80:]))
        out.append(("복구 뒤 건수가 백업 시점과 같다", (h.get("slots"), h.get("change_requests"), h.get("audit_log")) == (24, 8, 1),
                    f"slots={h.get('slots')} change_requests={h.get('change_requests')} audit_log={h.get('audit_log')}"))
        out.append(("복구된 것은 '처음 데이터'가 아니라 '백업 시점' 상태다", slot_start(client, "2027-04-10", "BS-0410-02") == "16:00", "BS-0410-02=" + slot_start(client, "2027-04-10", "BS-0410-02")))
        st = client.get(f"/api/reviews/{thread}", headers=SCHED).json()
        out.append(("승인 대기(체크포인트)도 함께 돌아왔다", st.get("status") == "interrupted", f"status={st.get('status')}"))

        bank_usage()
        compose("restart", "api")
        wait_health(60)
        st = client.get(f"/api/reviews/{thread}", headers=SCHED).json()
        out.append(("API만 재시작해도 승인 대기가 남는다", st.get("status") == "interrupted" and slot_start(client, "2027-04-09", "BS-0409-01") == "10:00", f"status={st.get('status')} · BS-0409-01=10:00"))

        bank_usage()
        compose("down")
        gone = not wait_health(3)
        up = compose("up", "-d", "--wait")
        h = wait_health(60)
        out.append(("down → up(볼륨 유지) 뒤에도 데이터가 그대로다", gone and up.returncode == 0 and h.get("slots") == 24 and h.get("audit_log") == 1,
                    f"내린 동안 응답 없음={gone} · slots={h.get('slots')} audit_log={h.get('audit_log')}"))
        ok = client.post(f"/api/reviews/{thread}/resume", json={"type": "approve"}, headers=MANAGER)
        out.append(("다시 올린 뒤 그 스레드를 승인하면 이어서 반영된다", ok.status_code == 200 and slot_start(client, "2027-04-09", "BS-0409-01") == "09:00",
                    f"{ok.status_code} · BS-0409-01=" + slot_start(client, "2027-04-09", "BS-0409-01")))
    return out


# ---------------------------------------------------------------------------
# S5. 보안 그룹 · 예산 알람 · 런북  (AWS에 접속하지 않습니다)
# ---------------------------------------------------------------------------
RISKY_RULES = [
    {"port": 22, "cidr": "0.0.0.0/0", "description": "SSH"},
    {"port": 5432, "cidr": "0.0.0.0/0", "description": ""},
    {"port": 8000, "cidr": "0.0.0.0/0", "description": "API 직접"},
]


def s5() -> list[Check]:
    out: list[Check] = []
    got = ops.audit_security_group(RISKY_RULES)
    want = ["NO_DESCRIPTION:5432", "NO_WEB_PORT", "PUBLIC_PORT:22", "PUBLIC_PORT:5432", "PUBLIC_PORT:8000", "SSH_NOT_SINGLE_IP"]
    out.append(("audit_security_group: 위험한 규칙을 모두 찾는다", got == want, " ".join(got)))
    fine = [{"port": 443, "cidr": "0.0.0.0/0", "description": "https"}, {"port": 22, "cidr": "198.51.100.4/32", "description": "ops"}]
    out.append(("audit_security_group: 안전한 규칙에는 빈 목록", ops.audit_security_group(fine) == [], ""))
    wide = ops.audit_security_group([{"port": 443, "cidr": "0.0.0.0/0", "description": "https"}, {"port": 22, "cidr": "10.0.0.0/8", "description": "사내"}])
    out.append(("SSH는 주소 하나(/32)만 허용한다", wide == ["SSH_NOT_SINGLE_IP"], " ".join(wide)))
    mine = json.loads((HERE / "aws" / "security-group.json").read_text(encoding="utf-8"))["inbound"]
    left = ops.audit_security_group(mine)
    out.append(("aws/security-group.json이 점검을 통과한다", left == [], " ".join(left) or f"규칙 {len(mine)}개"))
    out.append(("audit_billing_alarm: 한도 없음·너무 높음·알림 없음을 찾는다",
                ops.audit_billing_alarm({}) == ["NO_THRESHOLD", "NO_NOTIFY_TARGET"] and ops.audit_billing_alarm({"threshold_usd": 500, "notify": ["a@b"]}) == ["THRESHOLD_TOO_HIGH:500"], ""))
    alarm = json.loads((HERE / "aws" / "billing-alarm.json").read_text(encoding="utf-8"))
    left = ops.audit_billing_alarm(alarm)
    out.append(("aws/billing-alarm.json이 점검을 통과한다", left == [], " ".join(left) or f"월 {alarm.get('threshold_usd')}달러"))
    book = need_done("RUNBOOK.md", "S5")
    needs = ["restore.sh", "backup.sh", "deploy.sh", "docker compose up", "/health", "롤백", "미실행"]
    missing = [k for k in needs if k not in book]
    out.append(("RUNBOOK.md에 띄우기·배포·복구·롤백 명령과 '미실행' 표시가 있다", not missing, "빠진 것: " + ", ".join(missing) if missing else ""))
    syntax = run(["bash", "-n", "aws/user-data.sh"])
    out.append(("aws/user-data.sh 문법이 맞다(실행은 하지 않음)", syntax.returncode == 0, ""))
    return out


# ---------------------------------------------------------------------------
# S6. 스모크 테스트
# ---------------------------------------------------------------------------
def s6() -> list[Check]:
    text = need_done("tests/test_smoke.py", "S6")
    ensure_stack()
    out: list[Check] = []
    out.append(("테스트가 서비스 코드를 불러오지 않는다(바깥에서 요청만)", "import schedule_" not in text and "from app" not in text, ""))
    healthy = pytest_run()
    out.append(("정상 스택에서 전부 통과한다", healthy["exit_code"] == 0 and healthy["failed"] == 0, healthy["tail"]))
    out.append(("테스트가 6개 이상이다", healthy["passed"] >= 6, f"{healthy['passed']}개 통과"))
    again = pytest_run()
    out.append(("다시 돌려도 같은 결과다(테스트가 서로 순서에 기대지 않는다)", again["passed"] == healthy["passed"] and again["failed"] == 0, again["tail"]))

    with api() as client:  # 운영 중인 상황을 만든 뒤 읽기 전용 모드로 돌립니다: 반영 1건 + 승인 대기 1건
        client.post("/api/admin/reset", headers=MANAGER)
        t1 = client.post("/api/reviews", json={"cr_id": "CR-0408-01"}, headers=SCHED).json()["thread_id"]
        client.post(f"/api/reviews/{t1}/stream", headers=SCHED)
        t2 = client.post("/api/reviews", json={"cr_id": "CR-0408-02"}, headers=SCHED).json()["thread_id"]
        client.post(f"/api/reviews/{t2}/stream", headers=SCHED)
        ro = pytest_run(readonly=True)
        h = wait_health(10)
        kept = h.get("audit_log") == 1 and client.get(f"/api/reviews/{t2}", headers=SCHED).json().get("status") == "interrupted"
    out.append(("읽기 전용 모드(SMOKE_READONLY=1): 3개 이상 통과하고 나머지는 건너뛴다", ro["exit_code"] == 0 and ro["passed"] >= 3 and ro["skipped"] >= 1, ro["tail"]))
    out.append(("읽기 전용 모드는 데이터를 바꾸지 않는다(변경 기록·승인 대기 그대로)", kept, f"audit_log={h.get('audit_log')} · 승인 대기 유지={kept}"))

    bank_usage()
    compose("up", "-d", "--wait", "api", env={"PB_FAULT": "no_auth"})
    wait_health(60)
    with api() as client:
        leak = client.get("/api/change-requests").status_code
    faulty = pytest_run(readonly=True)
    out.append(("결함을 켠 스택(로그인 없이 통과)은 읽기 전용 테스트만으로도 잡힌다", leak == 200 and faulty["exit_code"] != 0 and faulty["failed"] >= 1, f"헤더 없는 요청 {leak} · {faulty['tail']}"))
    bank_usage()
    compose("up", "-d", "--wait", "api", env={"PB_FAULT": ""})
    wait_health(60)
    back = pytest_run(readonly=True)  # 결함은 인증에만 있었으므로 읽기 전용 테스트로 확인합니다(모델을 다시 부르지 않음)
    out.append(("결함을 끄면 다시 통과한다", back["exit_code"] == 0 and back["failed"] == 0, back["tail"]))
    return out


# ---------------------------------------------------------------------------
# S7. 배포 게이트 · 롤백
# ---------------------------------------------------------------------------
def s7() -> list[Check]:
    need_done("tests/test_smoke.py", "S6")
    ensure_stack()
    out: list[Check] = []
    with tempfile.TemporaryDirectory() as tmp:
        fresh, empty, one = Path(tmp) / "fresh", Path(tmp) / "empty", Path(tmp) / "one"
        for d in (fresh, empty, one):
            d.mkdir()
        (fresh / "a.dump").write_bytes(b"x" * 2048)
        ok = ops.deploy_gate(BASE, fresh)
        out.append(("테스트 통과 + 방금 만든 백업 → DEPLOY_OK", ok["verdict"] == "DEPLOY_OK" and ok["reasons"] == [] and ok["latest_backup"] == "a.dump", ok["smoke"]["tail"]))
        # 아래 세 가지는 백업 조건만 보는 검사입니다. 읽기 전용 게이트로 돌려 모델을 다시 부르지 않습니다.
        live_gate = {"readonly": True, "min_tests": 3}
        no = ops.deploy_gate(BASE, empty, **live_gate)
        out.append(("백업이 없으면 막는다", no["verdict"] == "DEPLOY_BLOCK" and no["reasons"] == ["NO_BACKUP"], " ".join(no["reasons"])))
        stale = ops.deploy_gate(BASE, fresh, now=time.time() + 7200, **live_gate)
        out.append(("백업이 1시간보다 오래됐으면 막는다", stale["verdict"] == "DEPLOY_BLOCK" and stale["reasons"][0].startswith("STALE_BACKUP(a.dump"), " ".join(stale["reasons"])))
        (empty / "z.dump").write_bytes(b"")
        zero = ops.deploy_gate(BASE, empty, **live_gate)
        out.append(("빈 백업 파일은 백업으로 치지 않는다", zero["reasons"] == ["EMPTY_BACKUP(z.dump)"], " ".join(zero["reasons"])))
        (one / "test_one.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
        few = ops.deploy_gate(BASE, fresh, tests_dir=one)
        out.append(("테스트 개수가 너무 적으면 '통과'로 치지 않는다", few["reasons"] == ["TOO_FEW_TESTS(1<6)"], " ".join(few["reasons"])))
        (empty / "z.dump").unlink()
        both = ops.deploy_gate("http://127.0.0.1:9", empty)
        out.append(("걸린 이유를 모두 적는다(서비스 응답 없음 + 백업 없음)", both["verdict"] == "DEPLOY_BLOCK" and len(both["reasons"]) == 2
                    and both["reasons"][0].startswith("SMOKE_FAILED") and both["reasons"][1] == "NO_BACKUP", " ".join(r[:40] for r in both["reasons"])))

        live = ops.deploy_gate(BASE, fresh, readonly=True, min_tests=3)
        out.append(("운영 중인 스택용 게이트(readonly)는 읽기 전용 테스트만 돌린다", live["verdict"] == "DEPLOY_OK" and live["smoke"]["skipped"] >= 1, live["smoke"]["tail"]))

    with api() as client:  # 배포가 운영 데이터를 건드리지 않는지 보려고 반영 1건 + 승인 대기 1건을 만들어 둡니다
        client.post("/api/admin/reset", headers=MANAGER)
        t1 = client.post("/api/reviews", json={"cr_id": "CR-0408-01"}, headers=SCHED).json()["thread_id"]
        client.post(f"/api/reviews/{t1}/stream", headers=SCHED)
        waiting = client.post("/api/reviews", json={"cr_id": "CR-0408-02"}, headers=SCHED).json()["thread_id"]
        client.post(f"/api/reviews/{waiting}/stream", headers=SCHED)
    bank_usage()
    good = run(["bash", "scripts/deploy.sh", "check2"])
    h = wait_health(60)
    out.append(("deploy.sh: 정상 버전은 백업 → 교체 → 게이트를 지나 배포된다", good.returncode == 0 and "DEPLOY_DONE check2" in good.stdout and h.get("version") == "check2",
                f"종료 코드 {good.returncode} · version={h.get('version')}"))
    with api() as client:
        still = client.get(f"/api/reviews/{waiting}", headers=SCHED).json().get("status")
    out.append(("배포 뒤에도 변경 기록과 승인 대기가 그대로다", h.get("audit_log") == 1 and still == "interrupted", f"audit_log={h.get('audit_log')} · 스레드 {still}"))
    bank_usage()
    bad = run(["bash", "scripts/deploy.sh", "check3"], env={"PB_FAULT": "no_auth"})
    h = wait_health(60)
    with api() as client:
        code = client.get("/api/change-requests").status_code
    out.append(("deploy.sh: 결함 있는 버전은 게이트가 막는다", bad.returncode == 1 and "DEPLOY_BLOCK" in bad.stdout, next((ln for ln in bad.stdout.splitlines() if "DEPLOY_BLOCK" in ln), "")[:70]))
    out.append(("막힌 뒤 이전 버전으로 되돌아가 있다", "ROLLBACK_OK check2" in bad.stdout and h.get("version") == "check2" and code == 401, f"version={h.get('version')} · 헤더 없는 요청 {code}"))
    return out


# ---------------------------------------------------------------------------
# S8. CI 워크플로 (GitHub에서 실행하지 않습니다 — 구조만 검사)
# ---------------------------------------------------------------------------
def s8() -> list[Check]:
    text = need_done(".github/workflows/ci.yml", "S8")
    doc = yaml.safe_load(text)
    on = doc.get("on", doc.get(True, {})) or {}  # YAML 1.1에서 on은 True로 읽힙니다
    jobs = doc.get("jobs", {})
    out: list[Check] = []
    out.append(("push(main)와 pull_request에서 실행된다", "pull_request" in on and "main" in ((on.get("push") or {}).get("branches") or []), ", ".join(map(str, on))))
    out.append(("작업 두 개: test → deploy", {"test", "deploy"} <= set(jobs), ", ".join(jobs)))
    if not {"test", "deploy"} <= set(jobs):
        return out
    test_runs = "\n".join(str(s.get("run", "")) for s in jobs["test"].get("steps", []))
    out.append(("test 작업이 스택을 올리고(--wait) pytest를 돌린다", "docker compose up" in test_runs and "--wait" in test_runs and "pytest" in test_runs, ""))
    cleanup = [s for s in jobs["test"].get("steps", []) if "docker compose down" in str(s.get("run", ""))]
    out.append(("실패해도 스택을 내린다(if: always())", bool(cleanup) and "always()" in str(cleanup[0].get("if", "")), ""))
    needs = jobs["deploy"].get("needs")
    out.append(("deploy는 test가 통과해야 시작한다(needs)", needs == "test" or needs == ["test"], f"needs={needs}"))
    cond = str(jobs["deploy"].get("if", ""))
    out.append(("deploy는 main에 push될 때만 실행한다", "refs/heads/main" in cond and "push" in cond, cond[:70]))
    out.append(("deploy가 scripts/deploy.sh를 부른다(백업·게이트·롤백 포함)", "deploy.sh" in "\n".join(str(s.get("run", "")) for s in jobs["deploy"].get("steps", [])), ""))
    out.append(("비밀값은 secrets에서만 받는다", "secrets.CI_POSTGRES_PASSWORD" in text.replace(" ", "") and "secrets." in json.dumps(jobs["deploy"])
                and "change-me" not in text and "BEGIN OPENSSH" not in text, ""))
    test_env = {k: str(v).replace(" ", "") for k, v in (jobs["test"].get("env") or {}).items()}
    out.append(("test 작업이 OPENAI_API_KEY를 secrets에서 받는다(파일에 키를 적지 않는다)", test_env.get("OPENAI_API_KEY") == "${{secrets.OPENAI_API_KEY}}"
                and not re.search(r"sk-[A-Za-z0-9]", text), ""))
    out.append(("권한은 최소로(contents: read), 작업마다 제한 시간", (doc.get("permissions") or {}).get("contents") == "read"
                and all("timeout-minutes" in j for j in jobs.values()), ""))
    return out


STAGES = {
    "S1": ("프리플라이트 (포트 · 환경변수)", s1), "S2": ("Dockerfile (층 캐시 · 비루트 · 헬스체크)", s2),
    "S3": ("Compose · 프록시", s3), "S4": ("백업 · 사고 · 복구 · 재시작", s4),
    "S5": ("보안 그룹 · 예산 알람 · 런북", s5), "S6": ("스모크 테스트 (pytest)", s6),
    "S7": ("배포 게이트 · 롤백", s7), "S8": ("CI 워크플로 (구조 검사)", s8),
}


def cleanup() -> None:
    if STATE["up"]:
        bank_usage()
    if (HERE / ENV_NAME).exists():
        compose("down", "-v", "--remove-orphans")
        (HERE / ENV_NAME).unlink()
    for name in MADE_BACKUPS:
        (HERE / "backups" / f"{name}.dump").unlink(missing_ok=True)
    run(["docker", "image", "rm", "-f", *[f"dalbit-schedule-api:{t}" for t in MADE_IMAGES]])


def main() -> int:
    parser = argparse.ArgumentParser(description="Unit 10 별책 미션 인수 기준 검사")
    parser.add_argument("--stage", default="", help="S1~S8 중 하나만 검사")
    args = parser.parse_args()
    chosen = [args.stage.upper()] if args.stage else list(STAGES)
    print(f"검사 대상: {HERE.name}/  (검사 전용 스택 {PROJECT} · 프록시 {PROXY_PORT} · DB {DB_PORT} · 로컬 Docker + 컨테이너의 OpenAI API 호출)")
    if set(chosen) & STACK_STAGES and not HAS_KEY:
        print(f"\n검사를 시작하지 못했습니다. {ops.KEY_HELP}")
        return 2
    if not shutil.which("docker") or run(["docker", "info"], timeout=30).returncode != 0:
        print("\nDocker에 연결할 수 없습니다. Docker Desktop이 켜져 있는지 확인하세요(docker info).")
        return 2
    if set(chosen) & STACK_STAGES:
        busy = [p for p in (DB_PORT, PROXY_PORT) if socket.socket().connect_ex(("127.0.0.1", p)) == 0]
        if busy:
            print(f"\n검사용 포트 {busy}를 다른 프로그램이 쓰고 있습니다. 이전 검사가 남았다면: docker compose -p {PROJECT} down -v")
            return 2
        write_check_env()
    total = passed = 0
    todo: list[str] = []
    try:
        for key in chosen:
            title, fn = STAGES[key]
            print(f"\n[{key}] {title}")
            try:
                results = fn()
            except NotImplementedError as exc:
                todo.append(key)
                print(f"  …  미구현 — {exc}")
                continue
            except Exception as exc:  # 구현 중 오류는 어떤 오류인지 보여 주고 다음 단계로
                todo.append(key)
                print(f"  ✗  실행 오류 — {type(exc).__name__}: {redact(str(exc))[:160]}")
                continue
            for label, ok, detail in results:
                total += 1
                passed += ok
                print(f"  {'✓' if ok else '✗'}  {label}" + (f"  ·  {redact(detail)}" if detail else ""))
    finally:
        cleanup()
    if USAGE["model_calls"] or USAGE["embed_calls"]:
        print(f"\n이번 검사에서 컨테이너 안의 API가 실제로 쓴 양 (서버의 /api/usage를 재시작 직전마다 거둔 합계 · 금액은 계산하지 않습니다)")
        print(f"  채팅 모델 {USAGE['model']} · 호출 {USAGE['model_calls']}회 · 입력 {USAGE['input_tokens']:,} / 출력 {USAGE['output_tokens']:,} 토큰 · "
              f"모델 응답 대기 합계 {USAGE['latency_ms'] / 1000:.1f}초(실측)")
        print(f"  임베딩 · 호출 {USAGE['embed_calls']}회 · 입력 {USAGE['embed_tokens']:,} 토큰")
    print(f"\n인수 기준 {passed}/{total} 통과" + (f" · 미구현 또는 오류 단계: {', '.join(todo)}" if todo else " · 모든 단계 구현됨"))
    return 0 if passed == total and not todo else 1


if __name__ == "__main__":
    raise SystemExit(main())
