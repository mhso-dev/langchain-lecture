"""Unit 09 별책 미션 · 서버 재시작 뒤 승인 이어 가기 (제공 파일)

진짜 서버 프로세스(uvicorn)를 띄워 승인 대기까지 진행하고, 서버를 강제로 끈 뒤 새 프로세스로 다시 켜서 승인합니다.
상태가 메모리가 아니라 PostgreSQL(체크포인트 테이블)에 있어야 통과합니다.
서버는 실제 OpenAI 모델을 부릅니다. OPENAI_API_KEY가 없으면 서버가 켜지지 않습니다.

실행 (저장소 루트에서):
    uv run python web/practice-book/post/unit-09/solution/demo_restart_resume.py
전용 스키마(pb_u09_restart)를 새로 만들어 쓰므로, 연습 중인 pb_u09의 내용은 건드리지 않습니다.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import schedule_core as core  # noqa: E402

SCHEMA = "pb_u09_restart"
PORT = int(os.environ.get("PB_U09_DEMO_PORT", "18091"))
BASE = f"http://127.0.0.1:{PORT}"
SCHED = {"X-User-Id": "u_sched_taeyang"}
MANAGER = {"X-User-Id": "u_mgr_bora"}


def start_server() -> subprocess.Popen:
    env = {**os.environ, "PB_U09_SCHEMA": SCHEMA, "PYTHONWARNINGS": "ignore", "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "schedule_api:app", "--app-dir", str(HERE), "--port", str(PORT),
                             "--log-level", "warning"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(150):
        if proc.poll() is not None:
            break  # 서버가 스스로 꺼졌습니다(대개 API 키 없음 또는 DB 접속 실패)
        try:
            if httpx.get(f"{BASE}/health", timeout=1).status_code == 200:
                return proc
        except httpx.HTTPError:
            time.sleep(0.2)
    proc.kill()
    raise RuntimeError("서버가 켜지지 않았습니다. OPENAI_API_KEY와 PostgreSQL 컨테이너를 확인하세요.")


def slot_time() -> str:
    with core.connect(SCHEMA) as conn:
        return core.slot_row(conn, "BS-0409-01")["start_at"]


def main() -> int:
    core.reset_database(SCHEMA)
    print(f"[준비] 스키마 {SCHEMA} 초기화 · BS-0409-01 시작 시각 {slot_time()}")

    first = start_server()
    print(f"[1] 서버 A 시작 (pid는 실행마다 다름) · {BASE}/health = 200")
    thread_id = httpx.post(f"{BASE}/api/reviews", json={"cr_id": "CR-0408-02"}, headers=SCHED).json()["thread_id"]
    text = httpx.post(f"{BASE}/api/reviews/{thread_id}/stream", headers=SCHED, timeout=120).text
    frames = [json.loads(line[6:]) for line in text.splitlines() if line.startswith("data: ")]
    print(f"[2] CR-0408-02 심사 스트림: {' → '.join(dict.fromkeys(f['type'] for f in frames))}")
    used = frames[-1].get("usage", {})
    print(f"    서버 A의 실제 모델 사용량: {used.get('model')} · 호출 {used.get('model_calls')}회 · 입력 {used.get('input_tokens')} / 출력 {used.get('output_tokens')} 토큰")
    state = httpx.get(f"{BASE}/api/reviews/{thread_id}", headers=MANAGER).json()
    print(f"[3] 서버 A에서 상태 = {state['status']} · 편성 시작 {slot_time()} (아직 그대로)")

    first.send_signal(signal.SIGKILL)  # 정상 종료 절차 없이 바로 죽입니다
    first.wait()
    try:
        httpx.get(f"{BASE}/health", timeout=1)
        down = False
    except httpx.HTTPError:
        down = True
    print(f"[4] 서버 A 강제 종료(SIGKILL) · 접속 불가 = {down}")

    second = start_server()
    try:
        state = httpx.get(f"{BASE}/api/reviews/{thread_id}", headers=MANAGER).json()
        print(f"[5] 서버 B(새 프로세스)에서 같은 스레드 상태 = {state['status']} · 대기 도구 = {state['pending']['action']}")
        done = httpx.post(f"{BASE}/api/reviews/{thread_id}/resume", json={"type": "approve"}, headers=MANAGER, timeout=120)
        body = done.json()
        print(f"[6] 서버 B에서 승인: HTTP {done.status_code} · 요청 상태 {body['change_request']['status']} · 결정 {body['change_request']['decided_by']}")
        print(f"    모델의 답: {' '.join(str(body['answer']).split())}")
        used = body.get("usage", {})
        print(f"    서버 B의 실제 모델 사용량: 호출 {used.get('model_calls')}회 · 입력 {used.get('input_tokens')} / 출력 {used.get('output_tokens')} 토큰")
        again = httpx.post(f"{BASE}/api/reviews/{thread_id}/resume", json={"type": "approve"}, headers=MANAGER, timeout=30)
        print(f"[7] 같은 승인을 한 번 더: HTTP {again.status_code} · {again.json()['detail']['code']}")
    finally:
        second.terminate()
        second.wait()
    with core.connect(SCHEMA) as conn:
        audit = conn.execute("SELECT count(*) AS n FROM audit_log WHERE cr_id = 'CR-0408-02'").fetchone()["n"]
    ok = (state["status"] == "interrupted" and done.status_code == 200 and again.status_code == 409
          and slot_time() == "2027-04-09T09:00" and audit == 1)
    print(f"[결과] 편성 시작 {slot_time()} · 변경 기록 {audit}건 · {'RESUMED_AFTER_RESTART ok' if ok else 'FAILED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
