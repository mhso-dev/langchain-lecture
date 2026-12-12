"""Unit 10 별책 미션 · 스모크 테스트 (학생용 뼈대)

떠 있는 서비스에 바깥에서 요청을 보내 '배포해도 되는 상태인가'를 확인합니다. 코드 안쪽을 불러오지 않습니다.
서비스 안의 모델은 실제 OpenAI 모델입니다. 모델의 문장은 실행마다 다를 수 있으므로 문장이 아니라
'편성표가 어떻게 바뀌었는가 · 요청 상태가 무엇인가 · 실제로 모델을 불렀는가(usage)'를 확인합니다.

    BASE_URL=http://127.0.0.1:18080 uv run pytest tests -q                    # 전체 (훈련용·CI용 스택)
    SMOKE_READONLY=1 BASE_URL=http://127.0.0.1:18080 uv run pytest tests -q   # 읽기 전용 (운영 중인 스택)

테스트는 두 종류입니다.
  - api 픽스처만 쓰는 테스트: 읽기만 합니다. 운영 중인 스택에 돌려도 데이터가 바뀌지 않습니다.
  - fresh 픽스처를 쓰는 테스트: 시작할 때 /api/admin/reset으로 데이터를 처음 상태로 되돌리고 변경을 일으킵니다.
    방금 띄운 빈 스택(CI·훈련용)에서만 돌립니다. SMOKE_READONLY=1이면 건너뜁니다.
"""

from __future__ import annotations

import json
import os

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:18080")
SCHED = {"X-User-Id": "u_sched_taeyang"}
MANAGER = {"X-User-Id": "u_mgr_bora"}
LEAD = {"X-User-Id": "u_yuna"}


@pytest.fixture()
def api() -> httpx.Client:
    """읽기 전용 테스트용. 데이터를 건드리지 않습니다."""
    with httpx.Client(base_url=BASE_URL, timeout=120) as client:  # 실제 모델 응답을 기다립니다
        yield client


@pytest.fixture()
def fresh(api: httpx.Client) -> httpx.Client:
    """데이터를 처음 상태로 되돌린 뒤 넘겨줍니다. 서로 순서에 기대지 않게 하려는 것입니다.

    운영 중인 스택에서는 절대 실행하면 안 되므로, SMOKE_READONLY=1이면 이 픽스처를 쓰는 테스트를 건너뜁니다.
    """
    if os.environ.get("SMOKE_READONLY") == "1":
        pytest.skip("읽기 전용 모드 — 데이터를 바꾸는 테스트는 건너뜁니다")
    assert api.post("/api/admin/reset", headers=MANAGER).status_code == 200
    return api


def frames(text: str) -> list[dict]:
    return [json.loads(line[6:]) for line in text.splitlines() if line.startswith("data: ")]


def review(api: httpx.Client, cr_id: str) -> tuple[str, list[dict]]:
    thread_id = api.post("/api/reviews", json={"cr_id": cr_id}, headers=SCHED).json()["thread_id"]
    return thread_id, frames(api.post(f"/api/reviews/{thread_id}/stream", headers=SCHED).text)


def slot_start(api: httpx.Client, date: str, slot_id: str) -> str:
    rows = api.get("/api/schedule", params={"date": date}, headers=SCHED).json()
    return next(r["start"] for r in rows if r["slot_id"] == slot_id)


def request_status(api: httpx.Client, cr_id: str) -> str:
    rows = api.get("/api/change-requests", headers=SCHED).json()
    return next(r["status"] for r in rows if r["cr_id"] == cr_id)


def test_health_reports_seeded_data(api):
    body = api.get("/health").json()
    assert body["status"] == "ok"
    assert (body["slots"], body["change_requests"], body["policy_chunks"]) == (24, 8, 6)
    assert body["version"]  # 어떤 이미지인지 알 수 있어야 합니다
    assert body["model"]  # 어떤 모델에 연결했는지도 보여야 합니다(키 없이 켜진 서비스가 아님)


def test_requests_without_session_are_rejected(api):
    assert api.get("/api/change-requests").status_code == 401
    assert api.post("/api/reviews", json={"cr_id": "CR-0408-01"}).status_code == 401


# TODO(S6): 아래 일곱 가지를 테스트로 씁니다(위 두 개를 본보기로). 이름은 test_로 시작하면 됩니다.
#   읽기만 하는 테스트는 api 픽스처를, 데이터를 바꾸는 테스트는 fresh 픽스처를 인자로 받습니다.
#   [api]   ① 계약 위반: cr_id가 형식에 안 맞으면 422 (저장되기 전에 거절되므로 읽기 전용입니다)
#   [api]   ①-2 로그인한 사용자의 조회: /api/me의 role, /api/schedule?date=2027-04-08이 1건 이상, 없는 사용자는 401
#   [fresh] ② 자동 확정: CR-0408-01을 심사하면 마지막 프레임의 type이 done, status가 idle이고 BS-0410-02(4월 10일)가 16:00, 요청 상태는 approved.
#              그 프레임의 usage(model_calls ≥ 1, input_tokens > 0)로 실제 모델이 일했는지도 확인합니다.
#   [fresh] ③ 승인 대기: CR-0408-02는 프레임이 interrupt → done으로 끝나고, BS-0409-01(4월 9일)은 아직 10:00
#   [fresh] ④ 승인 권한: 편성 담당의 /resume은 403, 다른 팀장(LEAD)의 조회는 403, 편성 책임자의 승인은 200 → 09:00, 한 번 더 승인하면 409
#   [fresh] ⑤ 규정 위반: CR-0408-03은 reject_change_request 도구가 불리고, 요청 상태가 rejected, BS-0408-03(4월 8일)은 15:00 그대로
#   [fresh] ⑥ 프록시가 스트림을 모으지 않는다: api.stream("POST", …)으로 열어 content-type이 text/event-stream이고 첫 줄이 step 프레임
# 도우미: review(api, cr_id) → (thread_id, 프레임 목록) · slot_start(api, 날짜, 편성번호) → "HH:MM" · request_status(api, cr_id) → 요청 상태
# 주의: 서비스 안의 모델은 실제 OpenAI 모델입니다. 모델의 문장은 실행마다 달라지므로 문장을 비교하지 말고 위처럼 '상태'를 확인하세요.
