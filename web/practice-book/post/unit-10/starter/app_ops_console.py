"""Unit 10 별책 미션 · 운영 콘솔 (제공 파일)

내 컴퓨터에 띄운 Compose 스택을 눈으로 보며 훈련하는 화면입니다. 버튼은 이 폴더의 스크립트와 docker compose 명령을 그대로 실행합니다.

    uv run streamlit run web/practice-book/post/unit-10/starter/app_ops_console.py --server.port 8673

환경변수 ENV_FILE(기본 .env)과 COMPOSE_PROJECT_NAME으로 다른 스택을 가리킬 수 있습니다.

컨테이너 안의 API는 실제 OpenAI 모델을 부릅니다. OPENAI_API_KEY가 셸 환경변수에 없으면 스택의 .env → 저장소 루트 .env 순서로
한 값만 읽어 이 프로세스 환경에 넣고, docker compose에 그대로 넘깁니다. 키 값은 화면과 실행 기록에 나오지 않습니다.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import httpx
import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ops_tools as ops  # noqa: E402

ENV_FILE = os.environ.get("ENV_FILE", ".env")
SCHED, MANAGER = {"X-User-Id": "u_sched_taeyang"}, {"X-User-Id": "u_mgr_bora"}


def read_env() -> dict[str, str]:
    try:
        return ops.load_env_file(HERE / ENV_FILE)
    except NotImplementedError:  # S1을 아직 구현하지 않았을 때: 화면은 뜨도록 최소한으로 읽습니다
        return dict(line.split("=", 1) for line in (HERE / ENV_FILE).read_text().splitlines() if "=" in line and not line.startswith("#")) \
            if (HERE / ENV_FILE).exists() else {}


ENV = read_env()
HAS_KEY = ops.ensure_openai_key(HERE / ENV_FILE)
BASE = f"http://127.0.0.1:{ENV.get('PROXY_PORT', '18080')}"
DOCKER_BIN = Path.home() / ".docker" / "bin"  # Docker Desktop이 명령을 여기에만 두는 경우가 있습니다
RUN_ENV = {**os.environ, "PATH": f"{os.environ.get('PATH', '')}:{DOCKER_BIN}", "ENV_FILE": ENV_FILE, "PYTHON": sys.executable, "PYTHONDONTWRITEBYTECODE": "1"}


def redact(text: str) -> str:
    """실행 기록에 키처럼 보이는 글이 섞여도 화면에 나오지 않게 가립니다."""
    key = os.environ.get("OPENAI_API_KEY", "")
    if key:
        text = text.replace(key, "[키 가림]")
    return re.sub(r"sk-[A-Za-z0-9_\-]{8,}", "[키 가림]", text)


def sh(cmd: list[str], extra: dict | None = None) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=str(HERE), env={**RUN_ENV, **(extra or {})}, capture_output=True, text=True, timeout=600)
    text = (proc.stdout + ("\n" + proc.stderr if proc.returncode else "")).strip()
    return proc.returncode, redact(text)


def compose(*args: str, extra: dict | None = None) -> tuple[int, str]:
    return sh(["docker", "compose", "--env-file", ENV_FILE, *args], extra)


def log(title: str, code: int, text: str) -> None:
    st.session_state.setdefault("log", []).insert(0, {"title": title, "code": code, "text": text})


def health() -> dict | None:
    try:
        res = httpx.get(f"{BASE}/health", timeout=3)
        return res.json() if res.status_code == 200 else None
    except httpx.HTTPError:
        return None


def call(method: str, path: str, headers: dict | None = None, **kwargs) -> httpx.Response | None:
    try:
        return httpx.request(method, BASE + path, headers=headers, timeout=120, **kwargs)  # 실제 모델 응답을 기다립니다
    except httpx.HTTPError:
        return None


st.set_page_config(page_title="Unit 10 운영 콘솔", layout="wide")
st.title("편성 변경 승인 API · 운영 콘솔")
st.caption(f"스택 설정 파일 `{ENV_FILE}` · 프록시 {BASE} · 이 화면의 버튼은 내 컴퓨터의 Docker에만 명령을 보냅니다(AWS·GitHub에는 접속하지 않습니다). "
           "컨테이너 안의 API는 실제 OpenAI 모델을 부릅니다.")
if not HAS_KEY:
    st.error(ops.KEY_HELP + " 키가 없으면 api 컨테이너가 켜지지 않습니다.")

# ---------------------------------------------------------------------------
# 1. 서비스 상태
# ---------------------------------------------------------------------------
st.subheader("1. 서비스 상태")
_, ps_text = compose("ps", "--all", "--format", "json")
rows = [json.loads(line) for line in ps_text.splitlines() if line.startswith("{")]
left, right = st.columns([3, 2])
with left:
    if rows:
        st.dataframe([{"서비스": r["Service"], "상태": r.get("State", ""), "헬스": r.get("Health", "") or "-",
                       "이미지": r.get("Image", ""), "열린 포트": ", ".join(sorted({f"{p.get('URL', '')}:{p['PublishedPort']}" for p in r.get("Publishers") or [] if p.get("PublishedPort")})) or "없음(내부 전용)"}
                      for r in sorted(rows, key=lambda r: r["Service"])], hide_index=True, width="stretch")
    else:
        st.warning("떠 있는 컨테이너가 없습니다. 아래 '스택 올리기'를 누르거나 터미널에서 `docker compose up -d --build --wait`를 실행하세요.")
    b1, b2, b3 = st.columns(3)
    if b1.button("스택 올리기 (up --wait)"):
        log("docker compose up -d --build --wait", *compose("up", "-d", "--build", "--wait"))
        st.rerun()
    if b2.button("API만 재시작 (restart api)"):
        log("docker compose restart api", *compose("restart", "api"))
        st.rerun()
    if b3.button("전부 내렸다 올리기 (down → up)"):
        code, text = compose("down")
        code2, text2 = compose("up", "-d", "--wait")
        log("docker compose down → up -d --wait  (볼륨은 지우지 않음)", code or code2, text + "\n" + text2)
        st.rerun()
with right:
    h = health()
    if h:
        m = st.columns(4)
        m[0].metric("버전", h.get("version", "?"))
        m[1].metric("편성(slots)", h["slots"])
        m[2].metric("변경 요청", h["change_requests"])
        m[3].metric("변경 기록", h["audit_log"])
        st.caption(f"`GET {BASE}/health` → status={h['status']} · 심사 스레드 {h['review_threads']}개 · 모델 {h['model']}")
        used = call("GET", "/api/usage", MANAGER)
        if used is not None and used.status_code == 200:
            chat, emb = used.json()["chat"], used.json()["embedding"]
            st.caption(f"이 API 컨테이너가 켜진 뒤 실제로 쓴 양(`GET /api/usage`) — 채팅 모델 호출 {chat['model_calls']}회 · 입력 {chat['input_tokens']:,} / 출력 {chat['output_tokens']:,} 토큰 · "
                       f"응답 대기 {chat['latency_ms'] / 1000:.1f}초 · 임베딩 호출 {emb['calls']}회 {emb['input_tokens']:,} 토큰. 재시작하면 0부터 다시 셉니다. 금액은 계산하지 않습니다.")
        if h["slots"] == 0:
            st.error("편성표가 비어 있습니다. 2번의 '복구'로 백업을 되돌리세요.")
    else:
        st.error(f"`GET {BASE}/health` 응답 없음 — API 또는 프록시가 내려가 있습니다.")

# ---------------------------------------------------------------------------
# 2. 백업 · 사고 · 복구
# ---------------------------------------------------------------------------
st.subheader("2. 백업 · 사고 · 복구 훈련")
dumps = sorted((HERE / "backups").glob("*.dump"), key=lambda p: p.stat().st_mtime, reverse=True) if (HERE / "backups").exists() else []
c1, c2, c3 = st.columns([2, 2, 3])
with c1:
    name = st.text_input("백업 이름", value="drill")
    if st.button("백업 만들기 (backup.sh)"):
        log(f"bash scripts/backup.sh {name}", *sh(["bash", "scripts/backup.sh", name]))
        st.rerun()
with c2:
    st.write("훈련용 사고: 편성표·변경 요청·변경 기록을 비웁니다.")
    if st.button("사고 내기 (incident.sh)"):
        log("bash scripts/incident.sh", *sh(["bash", "scripts/incident.sh"]))
        st.rerun()
with c3:
    pick = st.selectbox("복구할 백업", [d.name for d in dumps] or ["(백업 없음)"])
    if st.button("복구 (restore.sh)", disabled=not dumps):
        log(f"bash scripts/restore.sh backups/{pick}", *sh(["bash", "scripts/restore.sh", f"backups/{pick}"]))
        st.rerun()
if dumps:
    st.caption("백업 파일: " + " · ".join(f"`{d.name}` {d.stat().st_size // 1024}KB" for d in dumps[:6]))

# ---------------------------------------------------------------------------
# 3. 승인 대기와 재시작
# ---------------------------------------------------------------------------
st.subheader("3. 승인 대기는 재시작을 넘어 남는가")
a1, a2 = st.columns([2, 3])
with a1:
    if st.button("처음 상태로 (admin/reset)"):
        res = call("POST", "/api/admin/reset", MANAGER)
        st.session_state.pop("thread", None)
        log("POST /api/admin/reset", 0 if res is not None and res.status_code == 200 else 1, res.text if res is not None else "응답 없음")
        st.rerun()
    if st.button("승인 대기 만들기 (CR-0408-02 심사)"):
        res = call("POST", "/api/reviews", SCHED, json={"cr_id": "CR-0408-02"})
        if res is not None and res.status_code == 201:
            st.session_state["thread"] = res.json()["thread_id"]
            stream = call("POST", f"/api/reviews/{st.session_state['thread']}/stream", SCHED)
            if stream is None:
                log("POST /api/reviews → /stream (편성 담당)", 1, "응답 없음 — 모델 응답을 기다리다 끊겼거나 API가 내려가 있습니다.")
            else:  # 답 글자(token) 프레임은 빼고 진행 단계만 남깁니다. 마지막 done 프레임에 이 심사의 실제 사용량이 있습니다
                kept = [line for line in stream.text.splitlines() if line.startswith("data: ") and '"type": "token"' not in line and '"type":"token"' not in line]
                log("POST /api/reviews → /stream (편성 담당 · 실제 모델이 심사)", 0, "\n".join(kept)[-900:])
        else:
            log("POST /api/reviews", 1, res.text if res is not None else "응답 없음")
        st.rerun()
    if st.button("편성 책임자로 승인 (resume)", disabled="thread" not in st.session_state):
        res = call("POST", f"/api/reviews/{st.session_state['thread']}/resume", MANAGER, json={"type": "approve"})
        log("POST /resume (편성 책임자)", 0 if res is not None and res.status_code == 200 else 1,
            f"{res.status_code} {res.text[:300]}" if res is not None else "응답 없음")
        st.rerun()
with a2:
    thread = st.session_state.get("thread")
    if thread:
        state = call("GET", f"/api/reviews/{thread}", MANAGER)
        if state is None:
            st.error("API 응답 없음 — 스레드 상태를 읽을 수 없습니다. 스택을 다시 올린 뒤 이 화면을 새로 고치세요.")
        elif state.status_code != 200:
            st.warning(f"스레드 `{thread}` 조회 {state.status_code} — {state.text[:120]}")
        else:
            body = state.json()
            sched = call("GET", "/api/schedule", SCHED, params={"date": "2027-04-09"})
            start = next((r["start"] for r in sched.json() if r["slot_id"] == "BS-0409-01"), "?") if sched is not None and sched.status_code == 200 else "?"
            s = st.columns(3)
            s[0].metric("스레드 상태", "승인 대기" if body["status"] == "interrupted" else "끝남(idle)")
            s[1].metric("요청 상태", body["change_request"]["status"])
            s[2].metric("BS-0409-01 시작", start)
            st.caption(f"스레드 `{thread}` · 승인 전에는 10:00, 승인하면 09:00이 됩니다. 승인 대기는 DB(볼륨)에 저장되므로 1번의 재시작 버튼을 눌러도 남아야 합니다.")
    else:
        st.info("'승인 대기 만들기'를 누르면 편성 담당이 CR-0408-02를 심사 요청하고, 에이전트가 반영 직전에 멈춥니다.")

# ---------------------------------------------------------------------------
# 4. 배포 게이트
# ---------------------------------------------------------------------------
st.subheader("4. 배포 게이트")
g1, g2 = st.columns([2, 3])
with g1:
    fault = st.toggle("훈련용 결함 켜기 — 로그인 없이도 통과 (PB_FAULT=no_auth)", value=st.session_state.get("fault", False))
    if st.button("API에 적용"):
        st.session_state["fault"] = fault
        log(f"PB_FAULT={'no_auth' if fault else ''} docker compose up -d --wait api", *compose("up", "-d", "--wait", "api", extra={"PB_FAULT": "no_auth" if fault else ""}))
        st.rerun()
    if st.button("게이트 실행 (읽기 전용 테스트)"):
        try:
            st.session_state["gate"] = ops.deploy_gate(BASE, HERE / "backups", readonly=True, min_tests=3)
        except NotImplementedError as exc:
            st.session_state["gate"] = {"verdict": "미구현", "reasons": [str(exc)], "smoke": {"tail": ""}, "latest_backup": None}
        st.rerun()
with g2:
    gate = st.session_state.get("gate")
    if gate:
        (st.success if gate["verdict"] == "DEPLOY_OK" else st.error)(f"**{gate['verdict']}**" + (" — " + " · ".join(gate["reasons"]) if gate["reasons"] else ""))
        st.caption(f"pytest: {gate['smoke']['tail'] or '-'} · 최근 백업: {gate['latest_backup'] or '없음'}")
    else:
        st.info("게이트는 스모크 테스트가 전부 통과하고, 1시간 안에 만든 백업이 있을 때만 DEPLOY_OK를 냅니다. "
                "이 화면은 떠 있는 스택을 다루므로 데이터를 바꾸지 않는 읽기 전용 테스트만 돌립니다.")
    probe = call("GET", "/api/change-requests")
    if probe is not None:
        st.caption(f"헤더 없는 요청 `GET /api/change-requests` → **{probe.status_code}** " + ("(정상: 로그인 없이는 거절)" if probe.status_code == 401 else "(결함: 로그인 없이 통과)"))

# ---------------------------------------------------------------------------
# 실행 기록
# ---------------------------------------------------------------------------
st.subheader("실행 기록 (최근 것이 위)")
for item in st.session_state.get("log", [])[:5]:
    st.markdown(f"{'✅' if item['code'] == 0 else '❌'} `{item['title']}` · 종료 코드 {item['code']}")
    if item["text"]:
        st.code(item["text"][-900:], language="text")
