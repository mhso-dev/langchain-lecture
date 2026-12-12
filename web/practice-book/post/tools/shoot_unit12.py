"""Unit 12 별책 화면 캡처: 인수인계 보드(Streamlit)를 실제로 띄우고 눌러 가며 찍습니다.

보드의 항목과 이력은 SQLite 파일(BOARD_DB)에서 읽은 값이고, '3. 인수 브리핑'은 **실제 OpenAI 모델**이 씁니다
(OPENAI_API_KEY 필요 — 프로세스 환경변수로만 넘기고 어디에도 적지 않습니다). 12번과 14번을 찍을 때 모델을 한 번씩 부릅니다(모두 2번).
앱을 한 번 내렸다가 같은 파일로 다시 띄우고(재개), 다른 파일로도 띄워 보고(격리), 마지막에는 키를 뺀 환경으로 띄워 멈추는 화면을 찍습니다.
코딩 에이전트는 쓰지 않습니다.
"""

import os
import tempfile
from pathlib import Path

from shotkit import POST, browser_page, click, expect, fill, select, settle, shot, streamlit_app

SOL = POST / "unit-12" / "solution"
OUT = POST / "unit-12" / "screenshots"
WORK = Path(tempfile.mkdtemp(prefix="pb_u12_shots_"))
ENV = {"PYTHONDONTWRITEBYTECODE": "1", "BOARD_DB": str(WORK / "board.db"), "BOARD_TODAY": "2027-04-08"}
DESK, SCHED, MGR = "천하늘 · 데스크", "설태양 · 편성", "남보라 · 매니저"
APP, PORT = SOL / "app_handover_board.py", 8676
SLOW = 120000  # 실제 모델의 응답을 기다리는 시간(ms)
TALL = 2300    # 브리핑 구역이 들어가 화면이 길어졌습니다

if not os.environ.get("OPENAI_API_KEY", "").strip():
    raise SystemExit("OPENAI_API_KEY가 없습니다. 이 화면은 실제 모델로만 찍습니다.")
for old in OUT.glob("u12-*.png"):
    old.unlink()


def at(page, heading: str) -> None:
    """제목이 화면 위쪽에 오도록 본문을 굴립니다."""
    page.get_by_text(heading, exact=False).first.evaluate("el => el.scrollIntoView({block: 'start'})")
    page.locator('[data-testid="stMain"]').evaluate("el => el.scrollBy(0, -150)")
    page.wait_for_timeout(400)


def top(page) -> None:
    page.locator('[data-testid="stMain"]').evaluate("el => el.scrollTo(0, 0)")
    page.wait_for_timeout(300)


with streamlit_app(APP, PORT, env=ENV) as url:
    with browser_page(url, height=TALL) as page:
        expect(page, "보드가 비어 있습니다")
        shot(page, OUT / "u12-01-empty-board.png")

        click(page, "인수인계 글 5건 가져오기")                            # 글 5건 → 미결 6건, 모두 기한 미정
        expect(page, "새 항목 6 · 이어 붙임 4")
        settle(page)
        shot(page, OUT / "u12-02-import-five-notes-six-open.png")

        click(page, "인수인계 글 5건 가져오기")                            # 다시 가져와도 늘지 않는다
        expect(page, "이미 가져온 글 5")
        settle(page)
        shot(page, OUT / "u12-03-import-again-nothing-added.png")

        select(page, "확인할 글", "2027-04-08_day")                       # 오류: 받는 사람(설태양)이 아닌 사용자의 인수 확인
        click(page, "받았습니다")
        expect(page, "거절 — NOT_RECEIVER")
        settle(page)
        shot(page, OUT / "u12-04-ack-by-non-receiver-denied.png")

        select(page, "지금 사용자", SCHED)                                # 받는 사람이 누르면 기록된다
        select(page, "확인할 글", "2027-04-08_day")
        click(page, "받았습니다")
        expect(page, "확인하지 않은 인수인계 4건")
        settle(page)
        shot(page, OUT / "u12-05-ack-by-receiver-recorded.png")

        select(page, "항목", "RN-2704-011")                               # 오류: 날짜가 아닌 기한
        fill(page, "기한 (YYYY-MM-DD)", "내일")
        click(page, "기한 저장")
        expect(page, "거절 — BAD_DATE")
        settle(page)
        fill(page, "기한 (YYYY-MM-DD)", "2027-04-07")                     # 어제를 기한으로 → 기한 지남
        click(page, "기한 저장")
        expect(page, "기한 지남 1건")
        settle(page)
        shot(page, OUT / "u12-06-due-yesterday-overdue.png")

        select(page, "지금 사용자", MGR)                                  # 완료 전: 담당자가 아닌 매니저가 누르면 거절, 상태 그대로
        select(page, "항목", "RN-2704-008")
        click(page, "완료 처리")
        expect(page, "거절 — NOT_OWNER")
        settle(page)
        shot(page, OUT / "u12-07-complete-by-non-owner-denied.png")

        select(page, "지금 사용자", SCHED)                                # 완료 후: 담당자가 누르면 done, 완료자·시각 기록
        select(page, "항목", "RN-2704-008")
        click(page, "완료 처리")
        expect(page, "✔ 완료")
        settle(page)
        shot(page, OUT / "u12-08-complete-by-owner-done.png")

        click(page, "완료 처리")                                          # 오류: 이미 완료된 항목을 다시
        expect(page, "거절 — ALREADY_DONE")
        settle(page)
        shot(page, OUT / "u12-09-complete-again-already-done.png")

        select(page, "항목", "INC-2704-08")                               # 두 연결이 동시에 완료 → 한 번만 기록
        click(page, "완료를 동시에 두 번 누르기 (재현)")
        expect(page, "거절(ALREADY_DONE) / 기록됨")
        settle(page)
        shot(page, OUT / "u12-10-double-press-recorded-once.png")

        fill(page, "내용", "권민재 팀장 010-0000-0201 로 반납 독촉 전화")   # 기한 없이 직접 등록 · 연락처는 가려서 저장
        click(page, "올리기")
        expect(page, "manual-1")
        settle(page)
        shot(page, OUT / "u12-11-manual-item-phone-masked.png")

        click(page, "인수 브리핑 만들기 (실제 모델)")                       # 실제 모델 호출 1: 미결 5건의 브리핑을 받아 검증하고 저장
        expect(page, "저장됨 — 브리핑 1", SLOW)
        settle(page)
        shot(page, OUT / "u12-12-brief-real-model-saved.png")

        select(page, "항목", "BS-0408-05")                                # 브리핑을 만든 뒤 보드를 바꾸면(기한 지정) 화면이 알려 준다
        fill(page, "기한 (YYYY-MM-DD)", "2027-04-09")
        click(page, "기한 저장")
        expect(page, "이 브리핑을 만든 뒤 보드가 바뀌었습니다")
        settle(page)
        shot(page, OUT / "u12-13-brief-stale-after-board-change.png")

        click(page, "인수 브리핑 만들기 (실제 모델)")                       # 실제 모델 호출 2: 바뀐 보드로 다시 → 경고가 사라지고 사용량이 쌓인다
        expect(page, "저장됨 — 브리핑 2", SLOW)
        settle(page)
        shot(page, OUT / "u12-14-brief-again-usage-added.png")

with streamlit_app(APP, PORT, env=ENV) as url:                            # 재개: 앱을 내렸다가 같은 파일로 다시 띄움
    with browser_page(url, height=TALL) as page:
        expect(page, "아직 누른 버튼이 없습니다")
        expect(page, "manual-1")
        expect(page, "브리핑 2 ·")                                         # 저장된 브리핑과 그때의 사용량도 파일에서 다시 읽는다
        settle(page)
        shot(page, OUT / "u12-15-restart-state-kept.png")

with streamlit_app(APP, PORT, env={**ENV, "BOARD_DB": str(WORK / "other_team.db")}) as url:   # 격리: 다른 파일은 다른 보드
    with browser_page(url, height=TALL) as page:
        expect(page, "보드가 비어 있습니다")
        settle(page)
        shot(page, OUT / "u12-16-other-file-empty-board.png")

with streamlit_app(APP, PORT, env={**ENV, "OPENAI_API_KEY": ""}) as url:                      # 키가 없으면: 안내만 띄우고 멈춘다(.env가 없는 폴더에서 실행)
    with browser_page(url, height=620) as page:
        expect(page, "OPENAI_API_KEY가 없습니다")
        settle(page)
        shot(page, OUT / "u12-17-no-key-app-stops.png")

for leftover in WORK.glob("*"):
    leftover.unlink()
WORK.rmdir()
print("Unit 12 캡처 완료")
