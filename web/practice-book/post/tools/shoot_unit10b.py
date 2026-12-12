"""Unit 10B 별책 화면 캡처: 자막 검수 스튜디오(Streamlit)를 실제로 띄우고 눌러 가며 찍습니다.

검수는 실제 OpenAI 모델이 합니다(OPENAI_API_KEY 필요 — 프로세스 환경변수로만 넘기고 어디에도 적지 않습니다).
〔대본 주입〕 버튼 두 개만 모델을 부르지 않습니다. 작업 폴더는 임시 폴더에 만들고 끝나면 지웁니다.
"""

import os
import shutil
import tempfile
from pathlib import Path

from shotkit import POST, browser_page, click, expect, fill, select, settle, shot, streamlit_app

SOL = POST / "unit-10b" / "solution"
OUT = POST / "unit-10b" / "screenshots"
WORK = Path(tempfile.mkdtemp(prefix="pb_u10b_shots_")) / "workspace"
ENV = {"QC_WORKSPACE": str(WORK), "PYTHONDONTWRITEBYTECODE": "1", "LANGSMITH_TRACING": "false"}
A, B = "검수자 A · thread qc-a", "검수자 B · thread qc-b"
SLOW = 120000  # 실제 모델 실행 하나를 기다리는 시간(ms)

if not os.environ.get("OPENAI_API_KEY", "").strip():
    raise SystemExit("OPENAI_API_KEY가 없습니다. 이 화면은 실제 모델로만 찍습니다.")


def top(page) -> None:
    page.locator('[data-testid="stMain"]').evaluate("el => el.scrollTo(0, 0)")
    page.wait_for_timeout(300)


def bottom(page) -> None:
    page.locator('[data-testid="stMain"]').evaluate("el => el.scrollTo(0, el.scrollHeight)")
    page.wait_for_timeout(500)


try:
    with streamlit_app(SOL / "app_subtitle_studio.py", 8674, env=ENV) as url:
        with browser_page(url, height=1700) as page:
            expect(page, "1. 스레드별 상태")
            shot(page, OUT / "u10b-01-start-workspace.png")

            click(page, "검수 시작 (ep12)")                           # 승인 전: 실제 모델이 수정본 쓰기 직전에 멈춤
            expect(page, "승인 요청", SLOW)
            settle(page)
            top(page)
            shot(page, OUT / "u10b-02-pending-approval-before.png")

            page.reload()                                             # 재개: 브라우저를 새로 고쳐도 대기가 남아 있음
            page.wait_for_selector('[data-testid="stAppViewContainer"]')
            expect(page, "승인 요청")
            settle(page)
            top(page)
            shot(page, OUT / "u10b-03-reload-still-pending.png")

            select(page, "검수 스레드", B)                             # 격리: 다른 스레드에는 대기도 메모도 없음
            expect(page, "이 스레드에는 메모가 없습니다")
            top(page)
            shot(page, OUT / "u10b-04-other-thread-isolated.png")

            click(page, "검수 시작 (ep12)")                           # B는 거절
            expect(page, "승인 요청", SLOW)
            fill(page, "거절 사유", "화자 확인 전에는 쓰지 않음")
            click(page, "거절", exact=True)
            expect(page, "책임자가 거절함", SLOW)
            settle(page)
            top(page)
            shot(page, OUT / "u10b-05-thread-b-rejected.png")

            select(page, "검수 스레드", A)                             # A는 화자를 채워 승인
            expect(page, "승인 요청")
            fill(page, "C029 화자 이름 (책임자가 확인해 채움)", "나리")
            click(page, "화자를 채워 승인")
            expect(page, "판정: 공개 가능", SLOW)
            settle(page)
            top(page)
            shot(page, OUT / "u10b-06-approved-edit-after.png")
            bottom(page)
            shot(page, OUT / "u10b-07-fixed-diff-and-report.png")

            click(page, "가드 시험 〔대본 주입〕")                     # 오류·가드 (모델 호출 아님)
            expect(page, "승인 대기에서 멈춤")
            click(page, "원본 덮어쓰기 호출 넣기 〔대본 주입〕")
            expect(page, "〔대본 주입〕 원본 덮어쓰기 — ")
            click(page, "대기 없는 스레드에 승인 보내기")
            expect(page, "NOT_PENDING")
            settle(page)
            bottom(page)
            shot(page, OUT / "u10b-08-guardrails-and-errors.png")

            top(page)
            click(page, "작업 공간 초기화")                            # 화자를 채우지 않고 그대로 승인하면
            expect(page, "아직 누른 버튼이 없습니다")
            click(page, "검수 시작 (ep12)")
            expect(page, "승인 요청", SLOW)
            click(page, "그대로 승인")
            expect(page, "판정: 수정 후 재검수", SLOW)
            settle(page)
            top(page)
            shot(page, OUT / "u10b-09-approved-plain-speaker-left.png")

            select(page, "검수 스레드", B)                             # 앱을 다시 띄우기 전에 B를 승인 대기로 둠
            click(page, "검수 시작 (ep12)")
            expect(page, "승인 요청", SLOW)
            settle(page)
            top(page)
            shot(page, OUT / "u10b-10-before-app-restart-pending.png")

    with streamlit_app(SOL / "app_subtitle_studio.py", 8674, env=ENV) as url:   # 앱 프로세스를 내렸다 다시 띄움
        with browser_page(url, height=1700) as page:
            select(page, "검수 스레드", B)
            expect(page, "이 스레드에는 메모가 없습니다")
            settle(page)
            top(page)
            shot(page, OUT / "u10b-11-after-app-restart-pending-lost.png")
finally:
    shutil.rmtree(WORK.parent, ignore_errors=True)
print("Unit 10B 캡처 완료")
