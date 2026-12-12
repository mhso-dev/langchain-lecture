"""Unit 09 별책 화면 캡처: API 서버(uvicorn)와 Streamlit 승인 콘솔, 브라우저 콘솔을 실제로 띄워 눌러 가며 찍습니다.

전용 스키마 pb_u09_shots를 새로 만들어 씁니다. 서버 재시작 장면에서는 uvicorn 프로세스를 실제로 죽였다 다시 켭니다.
서버는 실제 OpenAI 모델을 부릅니다(OPENAI_API_KEY 필요). 화면의 답 문장은 모델이 그때 쓴 것이라 찍을 때마다 다릅니다.
그래서 기다릴 때는 모델의 문장이 아니라 화면이 직접 그리는 글자(프레임 줄, 사용량 표시, 대기함 상태)를 봅니다.
"""

import os
import subprocess

from shotkit import POST, PYTHON, browser_page, click, expect, select, settle, shot, start_process, stop_process, streamlit_app

SOL = POST / "unit-09" / "solution"
OUT = POST / "unit-09" / "screenshots"
SCHEMA, API_PORT = "pb_u09_shots", 18090
API = f"http://127.0.0.1:{API_PORT}"
ENV = {"PB_U09_SCHEMA": SCHEMA, "PB_U09_API": API, "PYTHONDONTWRITEBYTECODE": "1"}
WAIT = 120000  # 실제 모델 응답을 기다리는 시간(ms)
SCHED, MANAGER, LEAD = "설태양 · 편성 담당(scheduler)", "남보라 · 편성 책임자(manager)", "표유나 · 청춘뉴스팀 팀장(lead)"


def start_api():
    return start_process([PYTHON, "-m", "uvicorn", "schedule_api:app", "--app-dir", str(SOL), "--port", str(API_PORT),
                          "--log-level", "warning"], f"{API}/health", env=ENV)


def db(call: str) -> None:
    """과정 저장소의 파이썬으로 schedule_core 함수를 한 번 부릅니다(캡처용 파이썬에는 psycopg가 없습니다)."""
    subprocess.run([PYTHON, "-c", f"import schedule_core as core; core.{call}"], cwd=str(SOL), check=True,
                   env={**os.environ, **ENV, "PYTHONWARNINGS": "ignore"})


db(f"reset_database('{SCHEMA}')")
api = start_api()
try:
    with streamlit_app(SOL / "app_schedule_console.py", 8672, env=ENV) as url, browser_page(url) as page:
        expect(page, "변경 요청")
        shot(page, OUT / "u09-01-start-scheduler.png")

        select(page, "심사할 요청", "CR-0408-02")              # 승인 대상 → 스트림이 interrupt에서 끝남
        click(page, "심사 시작 (SSE 스트림)")
        expect(page, "앞에서 멈춤", WAIT)
        shot(page, OUT / "u09-02-stream-interrupted-before-approval.png")

        select(page, "사용자", MANAGER)                         # 편성 책임자의 대기함
        expect(page, "CR-0408-02 · 청춘 뉴스 브리핑")
        shot(page, OUT / "u09-03-manager-inbox-pending.png")

        click(page, "✅ 승인")
        expect(page, "이 결정에 쓴 실제 사용량", WAIT)           # 서버가 모델을 불러 답을 받은 뒤에만 나타나는 줄
        expect(page, "대기 중인 승인이 없습니다.", WAIT)
        shot(page, OUT / "u09-04-after-approval-schedule-changed.png")

        page.get_by_text("이 화면에서 시작한 심사 스레드").click()    # 같은 승인을 한 번 더 → 409
        settle(page)
        click(page, "승인 다시 보내기 (POST /resume)")
        expect(page, "NOT_PENDING")
        shot(page, OUT / "u09-05-duplicate-resume-409.png")

        select(page, "사용자", LEAD)                            # 다른 사용자 → 403
        click(page, "상태 조회 (GET)")
        expect(page, "NOT_OWNER")
        shot(page, OUT / "u09-06-other-user-403.png")

        select(page, "사용자", "(헤더 없이 요청)")                 # 헤더 없음 → 401
        expect(page, "NO_SESSION")
        shot(page, OUT / "u09-07-no-header-401.png")

        select(page, "사용자", SCHED)                           # 규정 위반 건 → 반려 기록
        select(page, "심사할 요청", "CR-0408-03")
        click(page, "심사 시작 (SSE 스트림)")
        expect(page, "status=idle", WAIT)
        expect(page, "이 심사 요청 하나의 실제 사용량", WAIT)
        shot(page, OUT / "u09-08-rule-reject-stream.png")

        select(page, "심사할 요청", "CR-0408-05")               # 맞바꿈 → 책임자가 반려
        click(page, "심사 시작 (SSE 스트림)")
        expect(page, "status=interrupted", WAIT)
        select(page, "사용자", MANAGER)
        expect(page, "CR-0408-05 ·", WAIT)
        select(page, "날짜", "2027-04-11")
        page.get_by_label("반려 사유").fill("토요일 생방송 인력 부족")
        page.get_by_label("반려 사유").press("Enter")
        settle(page)
        click(page, "❌ 반려")
        expect(page, "대기 중인 승인이 없습니다.", WAIT)          # 반려가 처리돼 대기함이 비었습니다
        shot(page, OUT / "u09-09-manager-reject-schedule-unchanged.png")

    # ----- 브라우저 콘솔(static/console.html) + 서버 재시작 -----
    db(f"reset_data('{SCHEMA}')")
    with browser_page(f"{API}/", width=1360, height=900, wait_selector="#requests tr") as page:
        page.locator('button[data-cr="CR-0408-02"]').click()
        expect(page, "스트림 종료(승인 대기)", WAIT)
        shot(page, OUT / "u09-10-web-console-interrupt.png")

        page.get_by_role("button", name="승인").click()          # 편성 담당이 승인 시도 → 403, 카드는 그대로
        expect(page, "403 NOT_APPROVER")
        shot(page, OUT / "u09-11-web-console-403-card-kept.png")
        thread_id = page.locator("#thread").inner_text()

        stop_process(api, hard=True)                            # 서버를 강제로 끕니다
        page.locator("#user").select_option("u_mgr_bora")       # 화면은 떠 있지만 서버가 없음 → 연결 오류 표시
        expect(page, "서버에 연결할 수 없습니다")
        shot(page, OUT / "u09-12-web-console-server-down.png")

        api = start_api()                                       # 새 프로세스로 다시 켭니다
        page.goto(f"{API}/?thread={thread_id}")
        page.wait_for_selector("#requests tr")
        page.locator("#user").select_option("u_mgr_bora")
        expect(page, "편성 책임자 승인 대기")
        shot(page, OUT / "u09-13-web-console-restored-after-restart.png")

        page.get_by_role("button", name="승인").click()
        expect(page, "결정 approve → 요청 상태 approved", WAIT)
        shot(page, OUT / "u09-14-web-console-approved-after-restart.png")
finally:
    stop_process(api)
print("Unit 09 캡처 완료")
