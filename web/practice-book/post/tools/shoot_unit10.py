"""Unit 10 별책 화면 캡처: 캡처 전용 Compose 스택을 실제로 띄우고, Streamlit 운영 콘솔을 눌러 가며 찍습니다.

스택 pb-u10-shots(프록시 18098 · DB 25458)를 새로 만들고, 끝나면 볼륨까지 지웁니다.
api 컨테이너는 실제 OpenAI 모델을 부릅니다. OPENAI_API_KEY는 이 프로세스의 환경변수로만 받아 docker compose에 넘깁니다
(.env.shots에는 적지 않습니다). 화면의 토큰 수·응답 시간은 그때 실제로 쓴 값이라 찍을 때마다 다릅니다.
"""

import os
import secrets
import subprocess
from pathlib import Path

from shotkit import POST, browser_page, click, expect, settle, shot, streamlit_app

SOL = POST / "unit-10" / "solution"
OUT = POST / "unit-10" / "screenshots"
ENV_NAME, PROJECT = ".env.shots", "pb-u10-shots"
ENV = {"ENV_FILE": ENV_NAME, "COMPOSE_PROJECT_NAME": PROJECT, "PYTHONDONTWRITEBYTECODE": "1", "PB_FAULT": "",
       "PATH": f"{os.environ['PATH']}:{Path.home() / '.docker' / 'bin'}"}


def compose(*args: str) -> None:
    subprocess.run(["docker", "compose", "--env-file", ENV_NAME, *args], cwd=str(SOL), env={**os.environ, **ENV}, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def done(page, title: str) -> None:
    """버튼이 실행한 명령이 '실행 기록' 맨 위에 올라올 때까지 기다립니다(재시작·복구는 수십 초 걸립니다)."""
    expect(page, title, timeout_ms=180000)
    settle(page, extra_ms=1200)


if not os.environ.get("OPENAI_API_KEY", "").strip():
    raise SystemExit("OPENAI_API_KEY가 없습니다. 캡처는 실제 모델을 부르는 스택으로 찍습니다.")
(SOL / ENV_NAME).write_text(f"POSTGRES_USER=sched\nPOSTGRES_PASSWORD=shots-{secrets.token_hex(8)}\nPOSTGRES_DB=schedule\n"
                            "APP_VERSION=v1\nDB_PORT=25458\nPROXY_PORT=18098\n", encoding="utf-8")
try:
    compose("up", "-d", "--build", "--wait")
    with streamlit_app(SOL / "app_ops_console.py", 8673, env=ENV) as url, browser_page(url, height=1500) as page:
        expect(page, "1. 서비스 상태")
        shot(page, OUT / "u10-01-stack-healthy.png")

        click(page, "승인 대기 만들기 (CR-0408-02 심사)")          # 승인 전: 반영 직전에 멈춤
        done(page, "POST /api/reviews → /stream (편성 담당 · 실제 모델이 심사)")
        shot(page, OUT / "u10-02-pending-approval-before.png")

        click(page, "백업 만들기 (backup.sh)")
        done(page, "bash scripts/backup.sh drill")
        shot(page, OUT / "u10-03-backup-ok.png")

        click(page, "사고 내기 (incident.sh)")                    # 오류 상태: 편성표가 비었다
        done(page, "bash scripts/incident.sh")
        expect(page, "편성표가 비어 있습니다")
        shot(page, OUT / "u10-04-incident-empty-schedule.png")

        click(page, "복구 (restore.sh)")
        done(page, "bash scripts/restore.sh backups/drill.dump")
        shot(page, OUT / "u10-05-restored-pending-kept.png")

        click(page, "API만 재시작 (restart api)")
        done(page, "docker compose restart api")
        shot(page, OUT / "u10-06-after-api-restart-still-pending.png")

        click(page, "전부 내렸다 올리기 (down → up)")
        done(page, "docker compose down → up -d --wait")
        shot(page, OUT / "u10-07-after-down-up-still-pending.png")

        click(page, "편성 책임자로 승인 (resume)")                 # 승인 후
        done(page, "POST /resume (편성 책임자)")
        shot(page, OUT / "u10-08-approved-after-restart.png")

        click(page, "게이트 실행 (읽기 전용 테스트)")
        expect(page, "DEPLOY_OK", timeout_ms=60000)
        settle(page)
        shot(page, OUT / "u10-09-gate-deploy-ok.png")

        page.get_by_text("훈련용 결함 켜기").click()               # 결함이 든 배포 → 게이트가 막음
        settle(page)
        click(page, "API에 적용")
        done(page, "PB_FAULT=no_auth docker compose up -d --wait api")
        click(page, "게이트 실행 (읽기 전용 테스트)")
        expect(page, "DEPLOY_BLOCK", timeout_ms=60000)
        settle(page)
        shot(page, OUT / "u10-10-gate-deploy-block-fault.png")

        compose("stop", "api")                                    # 오류 상태: API 컨테이너가 내려감
        page.reload()
        page.wait_for_selector('[data-testid="stAppViewContainer"]')
        expect(page, "응답 없음")
        settle(page)
        shot(page, OUT / "u10-11-api-down-error.png")
finally:
    compose("down", "-v", "--remove-orphans")
    (SOL / ENV_NAME).unlink(missing_ok=True)
    for dump in (SOL / "backups").glob("*.dump"):
        dump.unlink()
    subprocess.run(["docker", "image", "rm", "-f", "dalbit-schedule-api:v1"], env={**os.environ, **ENV}, capture_output=True)
print("Unit 10 캡처 완료")
