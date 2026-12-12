"""Unit 10 별책 미션 · 스모크 테스트 (해설용 완성본)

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


def test_contract_violation_is_422(api):
    assert api.post("/api/reviews", json={"cr_id": "wrong"}, headers=SCHED).status_code == 422


def test_session_can_read_schedule(api):
    assert api.get("/api/me", headers=SCHED).json()["role"] == "scheduler"
    assert len(api.get("/api/schedule", params={"date": "2027-04-08"}, headers=SCHED).json()) >= 1
    assert api.get("/api/me", headers={"X-User-Id": "u_nobody"}).status_code == 401


# ----- 아래는 데이터를 바꾸는 테스트입니다(fresh 픽스처). 운영 중인 스택에서는 건너뜁니다. -----
def test_auto_confirm_request_is_applied(fresh):
    api = fresh
    _, fr = review(api, "CR-0408-01")
    assert (fr[-1]["type"], fr[-1]["status"]) == ("done", "idle")
    assert fr[-1]["usage"]["model_calls"] >= 1 and fr[-1]["usage"]["input_tokens"] > 0  # 실제 모델이 일했습니다
    assert slot_start(api, "2027-04-10", "BS-0410-02") == "16:00"
    assert request_status(api, "CR-0408-01") == "approved"


def test_approval_request_pauses_before_change(fresh):
    api = fresh
    _, fr = review(api, "CR-0408-02")
    assert [f["type"] for f in fr][-2:] == ["interrupt", "done"]
    assert slot_start(api, "2027-04-09", "BS-0409-01") == "10:00"  # 승인 전에는 그대로


def test_only_manager_can_approve_and_only_once(fresh):
    api = fresh
    thread_id, _ = review(api, "CR-0408-02")
    assert api.post(f"/api/reviews/{thread_id}/resume", json={"type": "approve"}, headers=SCHED).status_code == 403
    assert api.get(f"/api/reviews/{thread_id}", headers=LEAD).status_code == 403
    ok = api.post(f"/api/reviews/{thread_id}/resume", json={"type": "approve"}, headers=MANAGER)
    assert ok.status_code == 200 and ok.json()["change_request"]["status"] == "approved"
    assert slot_start(api, "2027-04-09", "BS-0409-01") == "09:00"
    assert api.post(f"/api/reviews/{thread_id}/resume", json={"type": "approve"}, headers=MANAGER).status_code == 409


def test_rule_violation_is_rejected_without_change(fresh):
    api = fresh
    _, fr = review(api, "CR-0408-03")
    assert any(f["type"] == "tool_call" and f["tool"] == "reject_change_request" for f in fr)
    assert request_status(api, "CR-0408-03") == "rejected"
    assert slot_start(api, "2027-04-08", "BS-0408-03") == "15:00"


def test_stream_is_not_buffered_by_proxy(fresh):
    """프록시가 응답을 모아 보내면 첫 프레임이 끝날 때에야 옵니다. 첫 줄이 먼저 도착하는지 봅니다."""
    api = fresh
    thread_id = api.post("/api/reviews", json={"cr_id": "CR-0408-01"}, headers=SCHED).json()["thread_id"]
    with api.stream("POST", f"/api/reviews/{thread_id}/stream", headers=SCHED) as res:
        assert res.headers["content-type"].startswith("text/event-stream")
        first = next(res.iter_lines())
        assert first.startswith("data: ") and json.loads(first[6:])["type"] == "step"
