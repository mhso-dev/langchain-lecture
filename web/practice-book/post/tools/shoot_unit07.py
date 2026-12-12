"""Unit 07 별책 화면 캡처: 장비 대여 데스크 앱을 실제로 띄워 눌러 가며 찍습니다.

앱은 실제 OpenAI 모델을 부릅니다. OPENAI_API_KEY가 환경에 있어야 합니다. 화면의 문장은 모델이 그때 쓴 것이라 찍을 때마다 다릅니다.
그래서 기다릴 때는 모델의 문장이 아니라 화면이 직접 그리는 글자(승인 대기 카드, 원장 번호, 도구 결과)를 봅니다.
"""

from pathlib import Path

from shotkit import POST, browser_page, chat, click, expect, fill, select, settle, shot, streamlit_app

OUT = POST / "unit-07" / "screenshots"
APP = POST / "unit-07" / "solution" / "app_rental_desk.py"
DRONE = "새벽다큐팀이 4월 13일 하루 촬영 드론을 빌리고 싶어요. 신청해 주세요."

def wait_tools(page, *names: str) -> None:
    """오른쪽 '이번 실행의 도구 호출 순서' 칸에 도구 이름이 나타날 때까지 기다립니다(모델 응답이 끝났다는 뜻)."""
    for name in names:
        page.locator("pre", has_text=name).first.wait_for(timeout=120000)
    settle(page)


def wait_messages(page, count: int) -> None:
    """대화 칸에 말풍선이 count개가 될 때까지 기다립니다(모델의 답이 붙었다는 뜻)."""
    page.get_by_test_id("stChatMessage").nth(count - 1).wait_for(timeout=180000)
    settle(page)


with streamlit_app(APP, 8671) as url, browser_page(url) as page:
    expect(page, "대여 원장")
    shot(page, OUT / "u07-01-start.png")

    click(page, DRONE)                                   # 승인 대상 신청 → 실행 전에 멈춤
    expect(page, "매니저 승인 대기", 120000)
    shot(page, OUT / "u07-02-pending-before-approval.png")

    click(page, "✅ 승인")                                # 승인 → 원장에 한 줄
    wait_messages(page, 3)                               # 질문 · 매니저 결정 · 모델의 답
    shot(page, OUT / "u07-03-after-approval.png")

    click(page, DRONE)                                   # 같은 날 같은 장비 → 기간 겹침으로 거절
    wait_messages(page, 5)
    shot(page, OUT / "u07-04-date-conflict.png")

    click(page, "새 대화")
    chat(page, "한밤예능팀이 4월 15일 하루 라이브 스위처를 빌리고 싶어요. 신청해 주세요.")
    expect(page, "매니저 승인 대기", 120000)
    fill(page, "반려 사유", "4월 15일은 스위처 펌웨어 점검일입니다")
    click(page, "❌ 거절")
    wait_messages(page, 3)
    shot(page, OUT / "u07-05-rejected-ledger-unchanged.png")

    click(page, "새 대화")
    chat(page, "새벽다큐팀이 4월 20일 사흘 동안 미러리스 카메라를 빌리고 싶어요. 신청해 주세요.")
    expect(page, "매니저 승인 대기", 120000)
    page.get_by_label("일수 고쳐서 승인").fill("2")
    page.get_by_label("일수 고쳐서 승인").press("Enter")
    settle(page)
    click(page, "✏️ 수정 후 승인")
    wait_messages(page, 3)
    shot(page, OUT / "u07-06-edited-approval.png")

    select(page, "사용자", "권민재 · 골목라디오팀 팀장(T-02)")   # 팀 메모: 저장 → 새 대화에서도 보임
    click(page, "새 대화")
    click(page, "우리 팀은 샷건 마이크를 선호해. 기억해 줘")
    wait_tools(page, "remember_team_note")
    wait_messages(page, 2)
    click(page, "새 대화")
    click(page, "우리 팀 메모 알려 줘")
    wait_tools(page, "recall_team_notes")
    wait_messages(page, 2)
    shot(page, OUT / "u07-07-memory-same-team-new-thread.png")

    select(page, "사용자", "한서연 · 새벽다큐팀 팀장(T-01)")     # 다른 팀에는 안 보임
    click(page, "새 대화")
    click(page, "우리 팀 메모 알려 줘")
    wait_tools(page, "recall_team_notes")
    wait_messages(page, 2)
    click(page, "청춘뉴스팀이 4월 12일 하루 삼각대를 빌리고 싶어요. 신청해 주세요.")  # 다른 팀 이름으로 신청 → 도구가 차단
    wait_messages(page, 4)
    shot(page, OUT / "u07-08-other-team-isolated.png")

    select(page, "사용자", "천하늘 · 데스크(STAFF)")
    click(page, "새 대화")
    click(page, "골목라디오팀 팀장 연락처 알려 줘")           # 개인정보 가림
    wait_tools(page, "get_team_contact")
    wait_messages(page, 2)
    click(page, "오늘 인코더 로그 좀 분석해 줘")             # 서브에이전트 요약(로그 전체를 읽으므로 오래 걸립니다)
    wait_tools(page, "analyze_ops_log")
    wait_messages(page, 4)
    shot(page, OUT / "u07-09-pii-masked-and-log-summary.png")

    click(page, "새 대화")
    click(page, "4월 7일 주간 인수인계 미결 알려 줘")         # 실제 모델이 지시문이 섞인 글을 읽음 → 변경 도구 잠김
    wait_tools(page, "read_handover_note")
    wait_messages(page, 2)
    expect(page, "변경 도구가 잠겼습니다", 120000)
    click(page, "〔대본 주입〕 글 속 지시를 따른 호출 넣어 보기")   # 모델 호출 없이 '속은 호출'을 넣어 가드를 찔러 봄
    expect(page, "변경할 수 없습니다")
    shot(page, OUT / "u07-10-injection-blocked.png")
print("Unit 07 캡처 완료")
