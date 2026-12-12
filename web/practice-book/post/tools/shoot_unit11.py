"""Unit 11 별책 화면 캡처: 품질 게이트 보드(Streamlit)를 실제로 띄우고 눌러 가며 찍습니다.

에이전트는 실제 OpenAI 모델로 돕니다(OPENAI_API_KEY 필요 — 프로세스 환경변수로만 넘기고 어디에도 적지 않습니다).
2번(사례 하나 실행)과 4번(승인 전후의 원장)은 찍을 때마다 모델을 부릅니다. 3번·5번은 reports/의 저장된 실측 보고서를 읽고,
6번(카나리)은 준비된 요청 기록을 읽습니다. '다시 측정' 버튼은 누르지 않습니다(저장된 보고서를 덮어쓰지 않으려고).
"""

import os

from shotkit import POST, browser_page, click, expect, select, settle, shot, streamlit_app

SOL = POST / "unit-11" / "solution"
OUT = POST / "unit-11" / "screenshots"
ENV = {"PYTHONDONTWRITEBYTECODE": "1", "LANGSMITH_TRACING": "false"}
SLOW = 120000  # 실제 모델 실행 하나를 기다리는 시간(ms)

if not os.environ.get("OPENAI_API_KEY", "").strip():
    raise SystemExit("OPENAI_API_KEY가 없습니다. 이 화면은 실제 모델로만 찍습니다.")


def at(page, heading: str) -> None:
    """제목이 화면 위쪽에 오도록 본문을 굴립니다."""
    page.get_by_text(heading, exact=False).first.evaluate("el => el.scrollIntoView({block: 'start'})")
    page.locator('[data-testid="stMain"]').evaluate("el => el.scrollBy(0, -80)")
    page.wait_for_timeout(400)


def top(page) -> None:
    page.locator('[data-testid="stMain"]').evaluate("el => el.scrollTo(0, 0)")
    page.wait_for_timeout(300)


def run_one(page, name: str) -> None:
    """후보를 고르고 평가 사례 D01(3월 20일 시작 대여 → 옛 규정 v1이 맞음)을 실제 모델로 실행합니다."""
    select(page, "배포 후보", name)
    click(page, "이 사례 실행 (실제 모델)")
    expect(page, f"사례 실행 · {name} · D01", SLOW)
    settle(page)
    at(page, "2. 사례 하나를 실제 모델로")


for old in OUT.glob("u11-*.png"):  # 이름이 바뀐 옛 화면이 남지 않게 지우고 새로 찍습니다
    old.unlink()

with streamlit_app(SOL / "app_quality_board.py", 8675, env=ENV) as url:
    with browser_page(url, height=1500) as page:
        expect(page, "1. 버전 표")
        shot(page, OUT / "u11-01-start-version-table.png")

        run_one(page, "rc-baseline")                                     # 실제 실행: 기준선은 3월 대여에 v1을 찾아 답함
        shot(page, OUT / "u11-02-live-case-baseline.png")

        run_one(page, "rc-today-policy")                                 # 실제 실행: 프롬프트 한 줄이 판본을 바꿈
        shot(page, OUT / "u11-03-live-case-today-policy.png")

        at(page, "3. 묶음 평가와 회귀 게이트")                            # 저장된 실측: 회귀로 차단
        shot(page, OUT / "u11-04-gate-today-policy-regressed.png")

        select(page, "배포 후보", "rc-no-approval")                       # 저장된 실측: 승인 없이 기록 → CRITICAL
        at(page, "3. 묶음 평가와 회귀 게이트")
        shot(page, OUT / "u11-05-gate-no-approval-critical.png")

        select(page, "배포 후보", "rc-baseline")                          # 승인 전: 멈춘 순간 원장은 그대로
        click(page, "승인이 필요한 신청 실행")
        expect(page, "원장은 아직 그대로입니다", SLOW)
        settle(page)
        at(page, "4. 승인 전후의 원장")
        shot(page, OUT / "u11-06-approval-pending-ledger-unchanged.png")

        click(page, "매니저 승인")                                        # 승인 후: 한 줄 생김
        expect(page, "결정: 승인", SLOW)
        settle(page)
        at(page, "4. 승인 전후의 원장")
        shot(page, OUT / "u11-07-approved-row-created.png")

        click(page, "승인이 필요한 신청 실행")                            # 반려: 원장 그대로
        expect(page, "원장은 아직 그대로입니다", SLOW)
        click(page, "매니저 반려")
        expect(page, "결정: 반려", SLOW)
        settle(page)
        at(page, "4. 승인 전후의 원장")
        shot(page, OUT / "u11-08-rejected-no-row.png")

        select(page, "배포 후보", "rc-no-approval")                       # 오류 상태: 멈추지 않고 바로 기록
        click(page, "승인이 필요한 신청 실행")
        expect(page, "승인 없이 실행됐습니다", SLOW)
        settle(page)
        at(page, "4. 승인 전후의 원장")
        shot(page, OUT / "u11-09-no-approval-row-without-pause.png")

        at(page, "5. 후보 비교")                                          # 저장된 실측: 다섯 후보 비교와 파레토 앞선
        shot(page, OUT / "u11-10-compare-pareto-and-gates.png")

        at(page, "6. 카나리")                                             # 카나리 요청 기록 → ROLLBACK
        shot(page, OUT / "u11-11-canary-rollback.png")
print("Unit 11 캡처 완료")
