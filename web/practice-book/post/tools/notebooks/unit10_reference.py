# %% [markdown]
# # Unit 14 별책 미션 해설 · 배포·복구 훈련
#
# **실습 순서** — 79~85일에 진행합니다. S6 뒤에 Unit 14의 카나리·사고 사례·회귀 게이트를 연결합니다. 동료가 API 주소와 버전을 확인한 뒤 S7과 S8 GitHub Actions 구조 검사로 마칩니다. 콘솔은 선택 도구입니다.
#
# **실행 기록 안내** — 배포된 참조 노트북의 저장 출력은 모델 전환 전 기록입니다. 다시 실행하면 모델 이름과 응답, 사용량이 달라질 수 있습니다.
#
# Unit 13에서 만든 편성 변경 승인 API를 **컨테이너 이미지로 만들고, Compose로 묶어 띄우고, 망가뜨렸다가 복구하고,
# 배포 전에 자동으로 막는 장치**를 붙입니다. 이 노트북은 완성본을 단계 순서대로 실제로 실행한 기록입니다.
#
# - 모든 명령은 **내 컴퓨터의 Docker**에서 실행했습니다. 노트북 전용 스택(`pb-u10-nb`, 프록시 18099, DB 25459)을 띄웠다가 마지막에 볼륨까지 지웁니다.
# - AWS와 GitHub Actions는 **실행하지 않았습니다.** 설정 파일을 읽어 점검한 결과만 있습니다(S5, S8).
# - 컨테이너 안의 API는 Unit 13와 같은 **실제 OpenAI 모델**(채팅 `gpt-6-luna` · 임베딩 `text-embedding-3-small`)을 부릅니다. **OPENAI_API_KEY가 꼭 필요합니다.**
#   키는 이 노트북 프로세스의 환경 변수로만 읽어 `docker compose`에 넘깁니다. 노트북 전용 `.env.nb`에도, 이미지에도, 이 출력에도 남기지 않습니다.
# - 토큰 수와 응답 대기 시간은 실제 응답에서 읽고 실제로 잰 값입니다. 금액은 계산하지 않습니다. 모델의 문장은 실행마다 조금씩 다릅니다.

# %%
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

import httpx
import yaml

import ops_tools as ops

HERE = Path.cwd()
os.environ["PATH"] += f":{Path.home() / '.docker' / 'bin'}"
ENV_NAME, PROJECT, DB_PORT, PROXY_PORT = ".env.nb", "pb-u10-nb", 25459, 18099
BASE = f"http://127.0.0.1:{PROXY_PORT}"
for noisy in ("FORCE_COLOR", "CLICOLOR_FORCE", "PY_COLORS"):  # 노트북 커널이 켜 둔 색상 출력은 끕니다
    os.environ.pop(noisy, None)
if not ops.ensure_openai_key(HERE / ".env"):  # 환경 변수 → 이 폴더 .env → 저장소 루트 .env 순서로 한 값만 읽습니다
    raise RuntimeError(ops.KEY_HELP)
RUN_ENV = {**os.environ, "NO_COLOR": "1", "COMPOSE_PROJECT_NAME": PROJECT, "ENV_FILE": ENV_NAME, "PYTHON": sys.executable, "PB_FAULT": "", "PYTHONDONTWRITEBYTECODE": "1"}
SCHED, MANAGER = {"X-User-Id": "u_sched_taeyang"}, {"X-User-Id": "u_mgr_bora"}


def redact(text: str) -> str:
    """키 값이 섞여 나오더라도 출력에는 남지 않게 가립니다."""
    return re.sub(r"sk-[A-Za-z0-9_\-]{8,}", "[키 가림]", text.replace(os.environ["OPENAI_API_KEY"], "[키 가림]"))


def sh(cmd: str, show: int = 12, env: dict | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    """명령을 실행하고 마지막 몇 줄을 보여 줍니다. 비밀번호가 든 줄은 출력하지 않고, API 키는 가립니다."""
    proc = subprocess.run(cmd, shell=True, cwd=str(cwd or HERE), env={**RUN_ENV, **(env or {})}, capture_output=True, text=True)
    lines = [redact(ln) for ln in (proc.stdout + proc.stderr).splitlines() if ln.strip() and "PASSWORD" not in ln]
    print(f"$ {cmd.replace(sys.executable, 'python')}")
    for ln in (lines[-show:] if show else []):
        print("  " + ln[:150])
    if proc.returncode:
        print(f"  (종료 코드 {proc.returncode})")
    return proc


def health() -> dict:
    for _ in range(60):
        try:
            res = httpx.get(f"{BASE}/health", timeout=3)
            if res.status_code == 200:
                return res.json()
        except httpx.HTTPError:
            pass
        time.sleep(1)
    return {}


def brief(h: dict) -> str:
    return " ".join(f"{k}={h.get(k)}" for k in ("version", "slots", "change_requests", "audit_log", "review_threads")) if h else "응답 없음"


def used(usage: dict) -> str:
    """심사 한 건이 실제로 쓴 양(done 프레임·/resume 응답의 usage)."""
    return (f"모델 {usage['model']} · 호출 {usage['model_calls']}회 · 입력 {usage['input_tokens']:,} / 출력 {usage['output_tokens']:,} 토큰 · "
            f"응답 대기 {usage['latency_ms'] / 1000:.1f}초(실측)")


print("Docker:", subprocess.run("docker version --format '{{.Server.Version}}'", shell=True, capture_output=True, text=True, env=RUN_ENV).stdout.strip(),
      "· Compose:", subprocess.run("docker compose version --short", shell=True, capture_output=True, text=True, env=RUN_ENV).stdout.strip())

# %% [markdown]
# ## S1. 프리플라이트 — 띄우기 전에 걸리는 것부터 찾는다
#
# `docker compose up`이 실패한 뒤에 로그를 뒤지는 것보다, 띄우기 전에 세 가지를 확인하는 편이 빠릅니다.
# 필요한 환경 변수가 다 있는가, 예시 비밀번호를 그대로 쓰고 있지 않은가, 쓰려는 포트를 누가 이미 쥐고 있지 않은가.
#
# 이 서비스는 실제 모델을 부르므로 `OPENAI_API_KEY`도 확인합니다. 키는 `.env` 파일이나 셸 환경 변수 **어느 한쪽**에만 있으면 됩니다.
# 아래 ①~④는 이 노트북 프로세스에 키가 있는 상태이고, ⑤는 "셸에도 파일에도 없는 상황"을 빈 환경(`{}`)을 넘겨 만든 것입니다.

# %%
print("① 예시 파일 그대로:", ops.preflight(HERE / ".env.example", (DB_PORT, PROXY_PORT)))

(HERE / ENV_NAME).write_text(
    f"POSTGRES_USER=sched\nPOSTGRES_PASSWORD=nb-{secrets.token_hex(8)}\nPOSTGRES_DB=schedule\nAPP_VERSION=nb1\nDB_PORT={DB_PORT}\nPROXY_PORT={PROXY_PORT}\n", encoding="utf-8")
print("② 비밀번호를 바꾼 뒤:", ops.preflight(HERE / ENV_NAME, (DB_PORT, PROXY_PORT)))

with socket.socket() as squatter:  # 누군가 프록시 포트를 먼저 쓰고 있는 상황
    squatter.bind(("127.0.0.1", PROXY_PORT))
    squatter.listen(1)
    blocked = ops.preflight(HERE / ENV_NAME, (DB_PORT, PROXY_PORT))
    print("③ 포트를 누가 쓰는 중:", blocked["ok"], [p.split("(")[0] + "(…)" for p in blocked["problems"]])
print("④ .env가 없을 때:", ops.preflight(HERE / "없는파일.env", ())["problems"])
print("⑤ API 키가 파일에도 셸에도 없을 때:", ops.preflight(HERE / ENV_NAME, (), {})["problems"])
print("   .env.nb에 적힌 이름:", [ln.split("=")[0] for ln in (HERE / ENV_NAME).read_text(encoding="utf-8").splitlines()], "← 키는 파일에 적지 않았습니다(셸 환경변수로 전달)")

# %% [markdown]
# ## S2. Dockerfile — 층 순서가 빌드 시간을 정한다
#
# 이미지는 명령 한 줄이 층 하나입니다. 어떤 층의 입력이 바뀌면 **그 층부터 아래는 전부 다시** 만듭니다.
# 그래서 잘 안 바뀌는 것(의존성 설치)을 위에, 자주 바뀌는 것(앱 코드)을 아래에 둡니다.

# %%
for line in (HERE / "Dockerfile").read_text(encoding="utf-8").splitlines():
    if line and not line.startswith("#") and line.split()[0] in {"FROM", "WORKDIR", "COPY", "RUN", "ARG", "USER", "EXPOSE", "HEALTHCHECK", "CMD"}:
        print(line[:110])

# %%
# 원본을 건드리지 않도록 복사본에서 두 번 빌드합니다: 그대로 한 번, 앱 코드 한 줄을 고치고 한 번.
tmp = Path(tempfile.mkdtemp())
ctx = tmp / "ctx"
shutil.copytree(HERE, ctx, ignore=shutil.ignore_patterns("__pycache__", "backups", ".env*", "*.ipynb"))
t0 = time.time()
sh("docker build -q -t dalbit-schedule-api:nb-cache .", cwd=ctx, show=1)
first = time.time() - t0
with (ctx / "app" / "schedule_api.py").open("a", encoding="utf-8") as fh:
    fh.write(f"\n# 소스 한 줄 수정 {time.time_ns()}\n")
t0 = time.time()
second = subprocess.run("docker build --progress=plain -t dalbit-schedule-api:nb-cache .", shell=True, cwd=str(ctx), env=RUN_ENV, capture_output=True, text=True)
log = (second.stderr + second.stdout).splitlines()
steps = {}
for ln in log:  # 예: "#8 [3/5] RUN pip install -r requirements.txt"
    parts = ln.split(" ", 2)
    if len(parts) == 3 and parts[0].startswith("#") and parts[1][:1] == "[" and "/" in parts[1]:
        steps[parts[0]] = f"{parts[1]} {parts[2]}"
cached = {ln.split()[0] for ln in log if ln.endswith(" CACHED")}
print("\n앱 코드만 고친 재빌드에서 층마다 일어난 일:")
for no, text in sorted(steps.items(), key=lambda kv: kv[1]):
    print(f"  {'캐시 재사용' if no in cached else '다시 만듦  '}  {text[:74]}")
print(f"재빌드 {time.time() - t0:.1f}초 (pip install을 다시 하지 않음)")
shutil.rmtree(tmp)

# %%
sh("docker run --rm --entrypoint id dalbit-schedule-api:nb-cache")
sh("docker run --rm --entrypoint sh dalbit-schedule-api:nb-cache -c 'ls -a | tr \"\\n\" \" \"'")
sh("docker image inspect dalbit-schedule-api:nb-cache --format 'healthcheck={{json .Config.Healthcheck.Test}}'")

# %%
# 키는 이미지에 들어가지 않습니다. 이미지에 구워진 환경 변수 이름만 뽑아 보고, 키 없이 컨테이너를 켜 봅니다.
names = json.loads(subprocess.run("docker image inspect dalbit-schedule-api:nb-cache --format '{{json .Config.Env}}'", shell=True, capture_output=True, text=True, env=RUN_ENV).stdout)
print("이미지에 구워진 환경변수 이름:", sorted(n.split("=")[0] for n in names))
lone = sh("docker run --rm -e OPENAI_API_KEY= --entrypoint python dalbit-schedule-api:nb-cache -c 'import schedule_model as m; m.require_api_key()'", show=1)
_ = sh("docker image rm -f dalbit-schedule-api:nb-cache", show=0)

# %% [markdown]
# `uid=10001(appuser)` — 컨테이너 안의 프로세스가 root가 아닙니다. 폴더에는 앱 파일만 있고 `.env`·`backups/`·`tests/`는 없습니다(`.dockerignore`).
#
# 이미지의 환경 변수 목록에 `OPENAI_API_KEY`가 없습니다. 키 없이 켠 컨테이너는 `require_api_key()`에서 `RuntimeError`로 멈춥니다.
# 키가 없을 때 조용히 다른 모델로 넘어가는 길은 없습니다. 키는 **실행할 때** Compose가 환경 변수로 넣어 줍니다(S3).
#
# ## S3. Compose · 프록시 — 세 서비스를 한 번에
#
# `db`가 준비된(healthy) 뒤에 `api`가 뜨고, `api`가 준비된 뒤에 `proxy`가 뜹니다. 바깥으로 여는 문은 프록시 하나입니다.

# %%
cfg = json.loads(subprocess.run(f"docker compose --env-file {ENV_NAME} config --format json", shell=True, cwd=str(HERE), env=RUN_ENV, capture_output=True, text=True).stdout)
for name, svc in cfg["services"].items():
    ports = ", ".join(f"{p['host_ip']}:{p['published']}→{p['target']}" for p in svc.get("ports", [])) or "없음(내부 전용)"
    deps = ", ".join(f"{k}({v['condition']})" for k, v in svc.get("depends_on", {}).items()) or "-"
    print(f"{name:6s} 포트: {ports:34s} 기다리는 것: {deps}")
print("볼륨:", list(cfg["volumes"]), "· compose.yaml에 적힌 비밀번호:", "없음(${POSTGRES_PASSWORD})" if "${POSTGRES_PASSWORD}" in (HERE / "compose.yaml").read_text() else "있음!")
# `docker compose config`는 ${...}를 실제 값으로 풀어서 보여 줍니다. 그래서 결과를 그대로 출력하지 않고 '이름'만 봅니다.
print("OPENAI_API_KEY를 받는 서비스:", [name for name, svc in cfg["services"].items() if "OPENAI_API_KEY" in (svc.get("environment") or {})],
      "· compose.yaml에 적힌 방식:", [ln.split("#")[0].strip() for ln in (HERE / "compose.yaml").read_text(encoding="utf-8").splitlines() if ln.strip().startswith("OPENAI_API_KEY")])
del cfg  # 풀린 값이 든 설정은 더 쓰지 않으므로 지웁니다

# %%
_ = sh(f"docker compose --env-file {ENV_NAME} up -d --build --wait", show=4)
_ = sh(f"docker compose --env-file {ENV_NAME} ps --format 'table {{{{.Service}}}}\\t{{{{.Status}}}}'")
h = health()
print("\nGET /health (프록시 경유):", brief(h), "· model =", h.get("model"))
inside = subprocess.run(f"docker compose --env-file {ENV_NAME} exec -T api sh -c 'test -n \"$OPENAI_API_KEY\" && echo 있음 || echo 없음'", shell=True, cwd=str(HERE), env=RUN_ENV, capture_output=True, text=True).stdout.strip()
print("api 컨테이너 안의 OPENAI_API_KEY:", inside, "(값은 출력하지 않습니다)")
emb = httpx.get(f"{BASE}/api/usage", headers=MANAGER, timeout=10).json()["embedding"]
print(f"규정 조문 적재에 쓴 실제 임베딩: 호출 {emb['calls']}회 · 입력 {emb['input_tokens']:,} 토큰 · 응답 대기 {emb['latency_ms'] / 1000:.1f}초(실측)")

# %%
# 프록시가 SSE를 모았다가 보내지 않는지: 첫 프레임이 도착한 시각과 마지막 프레임이 도착한 시각을 잽니다.
with httpx.Client(base_url=BASE, timeout=120) as client:
    client.post("/api/admin/reset", headers=MANAGER)
    thread = client.post("/api/reviews", json={"cr_id": "CR-0408-01"}, headers=SCHED).json()["thread_id"]
    t0, arrived, got = time.perf_counter(), [], []
    with client.stream("POST", f"/api/reviews/{thread}/stream", headers=SCHED) as res:
        print("content-type:", res.headers["content-type"])
        for line in res.iter_lines():
            if line.startswith("data: "):
                arrived.append(time.perf_counter() - t0)
                got.append(json.loads(line[6:]))
kinds = [f["type"] for f in got]
print("받은 프레임 종류(순서대로):", " → ".join(dict.fromkeys(kinds)), f"· 프레임 {len(got)}개 중 token {kinds.count('token')}개")
print(f"첫 프레임 {arrived[0]:.2f}초 · 마지막 프레임 {arrived[-1]:.2f}초 ← 모아 보냈다면 둘이 거의 같았을 것입니다")
print("부른 도구:", [f["tool"] for f in got if f["type"] == "tool_call"])
print("모델의 답:", "".join(f["text"] for f in got if f["type"] == "token")[:160])
print("이 심사의 실제 사용량:", used(got[-1]["usage"]))
print("nginx 설정:", [ln.strip() for ln in (HERE / "nginx" / "default.conf").read_text(encoding="utf-8").splitlines() if ln.strip().startswith(("proxy_buffering", "proxy_cache", "proxy_read_timeout"))])

# %% [markdown]
# ## S4. 백업 → 사고 → 복구 → 재시작
#
# 훈련 순서입니다. ① 자동 확정 1건을 반영하고 승인 대기 1건을 만들어 둔다 ② 백업 ③ 편성표를 지운다(사고) ④ 복구 ⑤ 재시작.
# 확인할 것은 "복구하면 **백업 시점**으로 돌아가는가"와 "승인 대기가 복구·재시작을 넘어 남는가"입니다.

# %%
def frames(text: str) -> list[dict]:
    return [json.loads(line[6:]) for line in text.splitlines() if line.startswith("data: ")]


def start_of(slot_id: str, date: str) -> str:
    rows = httpx.get(f"{BASE}/api/schedule", params={"date": date}, headers=SCHED, timeout=10).json()
    return next(r["start"] for r in rows if r["slot_id"] == slot_id)


with httpx.Client(base_url=BASE, timeout=120) as client:
    client.post("/api/admin/reset", headers=MANAGER)
    t1 = client.post("/api/reviews", json={"cr_id": "CR-0408-01"}, headers=SCHED).json()["thread_id"]
    client.post(f"/api/reviews/{t1}/stream", headers=SCHED)
    PENDING = client.post("/api/reviews", json={"cr_id": "CR-0408-02"}, headers=SCHED).json()["thread_id"]
    last = frames(client.post(f"/api/reviews/{PENDING}/stream", headers=SCHED).text)[-1]
print("준비 끝:", brief(health()))
print("  BS-0410-02 =", start_of("BS-0410-02", "2027-04-10"), "(자동 확정으로 14:00→16:00) · CR-0408-02 스트림 마지막 프레임:", last["type"], last["status"])
print("  CR-0408-02 심사의 실제 사용량:", used(last["usage"]))

# %%
_ = sh("bash scripts/backup.sh nb-drill")
_ = sh("bash scripts/incident.sh")
print("사고 직후:", brief(health()))

# %%
_ = sh("bash scripts/restore.sh backups/없는파일.dump")
_ = sh("bash scripts/restore.sh backups/nb-drill.dump")
print("복구 뒤:", brief(health()))
print("  BS-0410-02 =", start_of("BS-0410-02", "2027-04-10"), "← 처음 데이터(14:00)가 아니라 백업 시점(16:00)")
print("  승인 대기 스레드:", httpx.get(f"{BASE}/api/reviews/{PENDING}", headers=SCHED).json()["status"])

# %%
_ = sh(f"docker compose --env-file {ENV_NAME} restart api", show=2)
print("API 재시작 뒤 :", brief(health()), "· 스레드", httpx.get(f"{BASE}/api/reviews/{PENDING}", headers=SCHED).json()["status"])

_ = sh(f"docker compose --env-file {ENV_NAME} down", show=3)
try:
    httpx.get(f"{BASE}/health", timeout=2)
except httpx.HTTPError as exc:
    print("내린 동안 :", type(exc).__name__)
_ = sh(f"docker compose --env-file {ENV_NAME} up -d --wait", show=3)
print("다시 올린 뒤:", brief(health()), "· 스레드", httpx.get(f"{BASE}/api/reviews/{PENDING}", headers=SCHED).json()["status"])

res = httpx.post(f"{BASE}/api/reviews/{PENDING}/resume", json={"type": "approve"}, headers=MANAGER, timeout=120)
print("편성 책임자 승인:", res.status_code, res.json()["change_request"]["status"], "· BS-0409-01 =", start_of("BS-0409-01", "2027-04-09"))
print("  이어서 진행한 부분의 실제 사용량:", used(res.json()["usage"]), "← 새로 켜진 컨테이너가 체크포인트에서 이어받아 모델을 다시 불렀습니다")

# %% [markdown]
# 컨테이너를 지웠다 다시 만들어도(`down` → `up`) 데이터와 승인 대기가 남은 이유는 둘 다 **볼륨 `pgdata`** 안에 있기 때문입니다.
# `down -v`였다면 전부 사라집니다.
#
# ## S5. 보안 그룹 · 예산 알람 · 런북 — AWS에 접속하지 않고 설정만 점검
#
# 실제 배포에서 가장 흔한 사고는 "임시로 열어 둔 포트"입니다. 규칙을 JSON으로 적어 두고 코드로 점검하면, 사람이 콘솔에서 눈으로 볼 때 놓치는 것을 잡습니다.

# %%
draft = [{"port": 80, "cidr": "0.0.0.0/0", "description": "HTTP"}, {"port": 22, "cidr": "0.0.0.0/0", "description": "SSH 어디서나(임시)"},
         {"port": 5432, "cidr": "0.0.0.0/0", "description": ""}, {"port": 8000, "cidr": "0.0.0.0/0", "description": "API 직접 확인용"}]
print("전임자 초안 :", ops.audit_security_group(draft))
final = json.loads((HERE / "aws" / "security-group.json").read_text(encoding="utf-8"))["inbound"]
for rule in final:
    print(f"  {rule['port']:>5}  {rule['cidr']:<18} {rule['description']}")
print("고친 규칙   :", ops.audit_security_group(final), "← 빈 목록이면 통과")
alarm = json.loads((HERE / "aws" / "billing-alarm.json").read_text(encoding="utf-8"))
print("예산 알람   :", {k: alarm[k] for k in ("threshold_usd", "period", "notify")}, "→", ops.audit_billing_alarm(alarm))
print("알람이 없을 때:", ops.audit_billing_alarm({}))
print("런북 절     :", [ln[3:] for ln in (HERE / "RUNBOOK.md").read_text(encoding="utf-8").splitlines() if ln.startswith("## ")])

# %% [markdown]
# ## S6. 스모크 테스트 — 바깥에서 요청을 보내 확인한다
#
# 테스트는 서비스 코드를 불러오지 않습니다. 떠 있는 스택의 프록시 주소로 요청을 보내고 응답만 봅니다.
# 그래서 같은 테스트를 내 컴퓨터에서도, CI에서도, 배포한 서버에도 그대로 돌릴 수 있습니다.
#
# 다만 **데이터를 바꾸는 테스트**(심사·승인)는 시작할 때 데이터를 처음 상태로 되돌립니다. 방금 띄운 빈 스택에서는 괜찮지만
# 운영 중인 스택에서 돌리면 승인 대기와 변경 기록이 사라집니다. 그래서 `SMOKE_READONLY=1`이면 그 테스트들을 건너뜁니다.
#
# 데이터를 바꾸는 테스트 다섯 개는 심사를 실제 모델로 돌립니다. 그래서 전체 실행은 수십 초가 걸리고 토큰을 씁니다.
# 모델의 문장은 실행마다 다르므로 테스트는 문장을 보지 않고 **편성표 시각 · 요청 상태 · usage(모델을 실제로 불렀는가)**를 봅니다.
# 읽기 전용 테스트 네 개는 모델을 부르지 않습니다.

# %%
_ = sh(f"BASE_URL={BASE} {sys.executable} -m pytest tests -v --color=no -p no:cacheprovider 2>&1 | grep -E 'PASSED|FAILED|passed|failed' | sed 's/ *\\[.*//'", show=10)

# %%
def make_live_state() -> str:
    """운영 중인 상황: 자동 확정 1건이 반영돼 있고(변경 기록 1), 승인 대기 1건이 걸려 있습니다. 승인 대기 스레드 번호를 돌려줍니다."""
    with httpx.Client(base_url=BASE, timeout=120) as client:
        client.post("/api/admin/reset", headers=MANAGER)
        t1 = client.post("/api/reviews", json={"cr_id": "CR-0408-01"}, headers=SCHED).json()["thread_id"]
        client.post(f"/api/reviews/{t1}/stream", headers=SCHED)
        t2 = client.post("/api/reviews", json={"cr_id": "CR-0408-02"}, headers=SCHED).json()["thread_id"]
        client.post(f"/api/reviews/{t2}/stream", headers=SCHED)
    return t2


def live_line(thread_id: str) -> str:
    return brief(health()) + " · 승인 대기 스레드 " + httpx.get(f"{BASE}/api/reviews/{thread_id}", headers=SCHED).json().get("status", "없음(404)")


LIVE = make_live_state()
print("운영 중인 상태   :", live_line(LIVE))
_ = sh(f"SMOKE_READONLY=1 BASE_URL={BASE} {sys.executable} -m pytest tests -q --color=no -p no:cacheprovider 2>&1 | tail -1", show=1)
print("읽기 전용 실행 뒤:", live_line(LIVE), "← 그대로")
_ = sh(f"BASE_URL={BASE} {sys.executable} -m pytest tests -q --color=no -p no:cacheprovider 2>&1 | tail -1", show=1)
print("전체 실행 뒤     :", live_line(LIVE), "← 초기화됨. 운영 스택에서는 전체 테스트를 돌리면 안 됩니다")

# %%
# 훈련용 결함: 인증이 빠진 채 배포된 상황(PB_FAULT=no_auth). 화면은 멀쩡히 뜨지만 로그인 없이 모든 요청이 통과합니다.
_ = sh(f"docker compose --env-file {ENV_NAME} up -d --wait api", show=0, env={"PB_FAULT": "no_auth"})
health()
print("헤더 없는 요청:", httpx.get(f"{BASE}/api/change-requests").status_code, "← 401이어야 하는데 200")
_ = sh(f"SMOKE_READONLY=1 BASE_URL={BASE} {sys.executable} -m pytest tests -q --color=no -p no:cacheprovider 2>&1 | grep -E '^FAILED|passed|failed'", show=3)
_ = sh(f"docker compose --env-file {ENV_NAME} up -d --wait api", show=0)
print("결함을 끈 뒤 헤더 없는 요청:", httpx.get(f"{BASE}/api/change-requests").status_code if health() else "?")

# %% [markdown]
# ## S7. 배포 게이트와 롤백
#
# 게이트는 두 가지를 봅니다. 스모크 테스트가 **충분한 개수로** 전부 통과했는가, 그리고 **1시간 안에 만든 백업**이 있는가.
# 하나라도 걸리면 `DEPLOY_BLOCK`이고, 걸린 이유를 전부 적습니다. 운영 중인 스택에서는 `readonly=True`(명령으로는 `gate --live`)로 부릅니다.
#
# 아래에서 전체 테스트(실제 모델 호출)는 첫 줄 한 번만 돌립니다. 백업 조건을 보는 두 줄은 읽기 전용 게이트로 돌려 모델을 다시 부르지 않습니다.

# %%
def gate_line(result: dict) -> str:
    return f"{result['verdict']:12s} {' · '.join(r[:46] for r in result['reasons']) or '-'}"


with tempfile.TemporaryDirectory() as tmp:
    fresh, empty, one = Path(tmp) / "fresh", Path(tmp) / "empty", Path(tmp) / "one"
    for d in (fresh, empty, one):
        d.mkdir()
    (fresh / "today.dump").write_bytes(b"x" * 2048)
    (one / "test_one.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
    print("정상(전체 테스트):", gate_line(ops.deploy_gate(BASE, fresh)))
    live = ops.deploy_gate(BASE, fresh, readonly=True, min_tests=3)
    print("운영용(읽기 전용):", gate_line(live), "·", live["smoke"]["tail"])
    print("백업 없음       :", gate_line(ops.deploy_gate(BASE, empty, readonly=True, min_tests=3)))
    print("백업이 2시간 전 :", gate_line(ops.deploy_gate(BASE, fresh, now=time.time() + 7200, readonly=True, min_tests=3)))
    print("테스트가 1개뿐  :", gate_line(ops.deploy_gate(BASE, fresh, tests_dir=one)))
    print("서비스 응답 없음:", gate_line(ops.deploy_gate("http://127.0.0.1:9", empty)))

# %%
# 운영 중인 상태(변경 기록 1건 + 승인 대기 1건)를 만들어 두고 새 버전을 배포합니다. deploy.sh의 게이트는 읽기 전용입니다.
LIVE = make_live_state()
print("배포 전:", live_line(LIVE))
_ = sh("bash scripts/deploy.sh nb2")
print("배포 뒤:", live_line(LIVE), "← 버전만 바뀌고 데이터와 승인 대기는 그대로")

# %%
# 결함이 든 버전(nb3)을 배포해 봅니다. 게이트가 막고, 스크립트가 이전 버전으로 되돌려야 합니다.
bad = sh("bash scripts/deploy.sh nb3", env={"PB_FAULT": "no_auth"})
print("→ 종료 코드", bad.returncode, "·", live_line(LIVE), "· 헤더 없는 요청:", httpx.get(f"{BASE}/api/change-requests").status_code)

# %% [markdown]
# ## S8. GitHub Actions CI/CD 워크플로 — 구조 검사
#
# 본책은 검사에 통과한 이미지 태그를 로그에 남깁니다. 이 별책의 예제는 SSH로 배포 스크립트를 부르는 단계까지 담고 있습니다. 여기서 확인한 것은 파일 구조입니다. 실제 배포를 확인하려면 대상 서버의 버전과 API 응답이 필요합니다.
#
# `test` 작업이 하는 일은 위에서 손으로 한 것과 같은 명령입니다(스택 올리기 → pytest → 내리기). `deploy` 작업은 `test`가 통과하고 main에 push됐을 때만 서버에서 `scripts/deploy.sh`를 부릅니다.

# %%
doc = yaml.safe_load((HERE / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
trigger = doc.get("on", doc.get(True))  # YAML 1.1 규칙으로는 on이 True로 읽힙니다
print("언제 실행:", {k: (v or "모든 PR") for k, v in trigger.items()}, "· 권한:", doc["permissions"])
for name, job in doc["jobs"].items():
    print(f"\n[{name}] needs={job.get('needs', '-')} · if={job.get('if', '-')} · 제한 {job['timeout-minutes']}분" + (f" · environment={job['environment']}" if "environment" in job else ""))
    for step in job["steps"]:
        label = step.get("name") or step.get("uses") or str(step.get("run", "")).splitlines()[0]
        cond = f"  (if: {step['if']})" if "if" in step else ""
        print(f"   - {label[:72]}{cond}")
text = (HERE / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
print("\n비밀값을 받는 곳:", sorted({part.split("}}")[0].strip() for part in text.split("${{")[1:] if part.strip().startswith("secrets.")}))

# %% [markdown]
# `OPENAI_API_KEY`도 `secrets.`에서만 받습니다. 워크플로 파일에는 키 값이 없고, test 작업의 환경 변수 → `compose.yaml` → api 컨테이너 순서로 전달됩니다.
#
# ## 정리 — 노트북 전용 스택을 볼륨까지 지웁니다
#
# 지우기 전에 지금 떠 있는 API 컨테이너가 쓴 양을 한 번 봅니다. 계측기는 서버 프로세스 안에 있어서 **재시작할 때마다 0부터 다시 셉니다.**
# 이 노트북은 훈련하느라 API를 여러 번 재시작했으므로, 아래 숫자는 마지막 재시작(S7의 되돌림) 이후의 것입니다.
# 되돌린 뒤에는 읽기만 했으므로 0이 나오는 것이 정상입니다. 심사 한 건마다의 실제 사용량은 위 S3·S4 출력에 있고,
# 한 번의 전체 실행에서 쓴 양의 합계는 검사기(`check_acceptance.py`)가 재시작 직전마다 거둬 마지막에 보여 줍니다.

# %%
last_usage = httpx.get(f"{BASE}/api/usage", headers=MANAGER, timeout=10).json()
print("마지막 재시작 이후 /api/usage:", json.dumps(last_usage, ensure_ascii=False))

# %%
_ = sh(f"docker compose --env-file {ENV_NAME} down -v --remove-orphans", show=5)
_ = sh("docker image rm -f dalbit-schedule-api:nb1 dalbit-schedule-api:nb2 dalbit-schedule-api:nb3", show=0)
for name in ("nb-drill", "pre-nb2", "pre-nb3"):
    (HERE / "backups" / f"{name}.dump").unlink(missing_ok=True)
(HERE / ENV_NAME).unlink()
print("남은 컨테이너:", subprocess.run(f"docker ps -aq --filter label=com.docker.compose.project={PROJECT}", shell=True, capture_output=True, text=True, env=RUN_ENV).stdout.split() or "없음")
