"""실제 PostgreSQL(`daypilot_test`) 기반 멀티테넌트 인가(401/403/404), 일괄 정리 2단계 확인 동시성(409), SSE·경계값 통합 테스트."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from uuid import uuid4

import httpx
import pytest
import pytest_asyncio

from daypilot.api.app import app, lifespan
from daypilot.infra.db import reset_test_schema_tables


def _extract_sse_summary(raw_stream: str) -> dict:
    for frame in raw_stream.strip().split("\n\n"):
        lines = frame.splitlines()
        if len(lines) >= 2 and lines[0].strip() == "event: summary":
            data_line = next(line for line in lines if line.startswith("data:"))
            return json.loads(data_line.split("data:", 1)[1].strip())
    raise AssertionError(f"summary 이벤트가 SSE 응답에 없습니다: {raw_stream}")


@pytest_asyncio.fixture
async def api_client(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[httpx.AsyncClient]:
    monkeypatch.setenv("DAYPILOT_DB_SCHEMA", "daypilot_test")
    monkeypatch.setenv("DAYPILOT_AGENT_MODE", "deterministic")

    async with lifespan(app):
        await reset_test_schema_tables(app.state.pool, "daypilot_test")
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            yield client
        await reset_test_schema_tables(app.state.pool, "daypilot_test")


@pytest.mark.asyncio
async def test_missing_or_blank_user_header_returns_401(api_client: httpx.AsyncClient) -> None:
    health = await api_client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["db_schema"] == "daypilot_test"

    no_header = await api_client.get("/api/tasks")
    assert no_header.status_code == 401

    blank_header = await api_client.get("/api/tasks", headers={"X-User-Id": "   "})
    assert blank_header.status_code == 401


@pytest.mark.asyncio
async def test_goal_decompose_and_cross_tenant_task_isolation_403(api_client: httpx.AsyncClient) -> None:
    alice = {"X-User-Id": "demo-alice"}
    bob = {"X-User-Id": "demo-bob"}

    decomp = await api_client.post(
        "/api/goals/decompose",
        headers=alice,
        json={
            "goal_title": "DayPilot 프로덕션 배포 파이프라인 구축",
            "target_date": "2026-12-20",
            "daily_focus_hours": 4.0,
        },
    )
    assert decomp.status_code == 200
    body = decomp.json()
    assert body["agent_mode"] == "deterministic"
    assert len(body["tasks"]) >= 3

    alice_tasks = (await api_client.get("/api/tasks", headers=alice)).json()
    bob_tasks = (await api_client.get("/api/tasks", headers=bob)).json()
    assert len(alice_tasks) == len(body["tasks"])
    assert bob_tasks == []

    # Bob이 Alice의 할일 상태를 수정하려 시도 -> 403 Forbidden
    target_task_id = alice_tasks[0]["id"]
    forbidden = await api_client.patch(
        f"/api/tasks/{target_task_id}/status",
        headers=bob,
        json={"status": "DONE"},
    )
    assert forbidden.status_code == 403

    # Alice 본인은 정상 수정 가능 -> 200 OK
    allowed = await api_client.patch(
        f"/api/tasks/{target_task_id}/status",
        headers=alice,
        json={"status": "IN_PROGRESS"},
    )
    assert allowed.status_code == 200
    assert allowed.json()["status"] == "IN_PROGRESS"


@pytest.mark.asyncio
async def test_f05_cross_tenant_goal_and_task_references_blocked_with_403_and_404(
    api_client: httpx.AsyncClient,
) -> None:
    alice = {"X-User-Id": "demo-alice"}
    bob = {"X-User-Id": "demo-bob"}

    decomp = await api_client.post(
        "/api/goals/decompose",
        headers=alice,
        json={
            "goal_title": "멀티테넌트 참조 무결성 목표",
            "target_date": "2027-01-10",
            "daily_focus_hours": 4.0,
        },
    )
    assert decomp.status_code == 200
    alice_goal_id = decomp.json()["goal_id"]
    alice_task_id = decomp.json()["tasks"][0]["id"]

    # 1. 타 사용자 goal_id 참조 -> 403 Forbidden
    foreign_goal = await api_client.post(
        "/api/tasks",
        headers=bob,
        json={"title": "Bob이 Alice 목표에 연결 시도", "goal_id": alice_goal_id},
    )
    assert foreign_goal.status_code == 403

    # 2. 존재하지 않는 goal_id 및 잘못된 UUID 형식 -> 404 Not Found
    missing_goal = await api_client.post(
        "/api/tasks",
        headers=alice,
        json={"title": "없는 목표 참조", "goal_id": str(uuid4())},
    )
    assert missing_goal.status_code == 404

    malformed_goal = await api_client.post(
        "/api/tasks",
        headers=alice,
        json={"title": "잘못된 목표 ID", "goal_id": "not-a-valid-uuid"},
    )
    assert malformed_goal.status_code == 404

    # 3. 본인 goal_id 참조 -> 201 Created
    own_goal_task = await api_client.post(
        "/api/tasks",
        headers=alice,
        json={"title": "Alice 본인 목표 하위 할일", "goal_id": alice_goal_id},
    )
    assert own_goal_task.status_code == 201
    assert own_goal_task.json()["goal_id"] == alice_goal_id

    # 4. 타 사용자 task_id 참조 타임블록 생성 -> 403 Forbidden
    foreign_task_block = await api_client.post(
        "/api/time-blocks",
        headers=bob,
        json={
            "title": "Bob이 Alice 할일에 블록 연결 시도",
            "task_id": alice_task_id,
            "start_at": "2026-12-02T09:00:00+09:00",
            "end_at": "2026-12-02T10:00:00+09:00",
        },
    )
    assert foreign_task_block.status_code == 403

    # 5. 존재하지 않는 task_id 및 잘못된 UUID 형식 -> 404 Not Found
    missing_task_block = await api_client.post(
        "/api/time-blocks",
        headers=alice,
        json={
            "title": "없는 할일 블록",
            "task_id": str(uuid4()),
            "start_at": "2026-12-02T09:00:00+09:00",
            "end_at": "2026-12-02T10:00:00+09:00",
        },
    )
    assert missing_task_block.status_code == 404

    malformed_task_block = await api_client.post(
        "/api/time-blocks",
        headers=alice,
        json={
            "title": "잘못된 할일 ID 블록",
            "task_id": "invalid-uuid",
            "start_at": "2026-12-02T09:00:00+09:00",
            "end_at": "2026-12-02T10:00:00+09:00",
        },
    )
    assert malformed_task_block.status_code == 404

    # 6. 본인 task_id 참조 타임블록 생성 -> 201 Created
    own_task_block = await api_client.post(
        "/api/time-blocks",
        headers=alice,
        json={
            "title": "Alice 정상 집중 블록",
            "task_id": alice_task_id,
            "start_at": "2026-12-02T09:00:00+09:00",
            "end_at": "2026-12-02T10:00:00+09:00",
        },
    )
    assert own_task_block.status_code == 201
    assert own_task_block.json()["block"]["task_id"] == alice_task_id


@pytest.mark.asyncio
async def test_time_block_conflict_detection_via_api(api_client: httpx.AsyncClient) -> None:
    alice = {"X-User-Id": "demo-alice"}

    b1 = await api_client.post(
        "/api/time-blocks",
        headers=alice,
        json={
            "title": "오전 딥워크",
            "start_at": "2026-12-02T09:00:00+09:00",
            "end_at": "2026-12-02T11:00:00+09:00",
        },
    )
    assert b1.status_code == 201
    assert b1.json()["has_conflict"] is False

    # 끝점 접촉(11:00~12:00) -> 충돌 아님
    b2 = await api_client.post(
        "/api/time-blocks",
        headers=alice,
        json={
            "title": "코드 리뷰",
            "start_at": "2026-12-02T11:00:00+09:00",
            "end_at": "2026-12-02T12:00:00+09:00",
        },
    )
    assert b2.status_code == 201
    assert b2.json()["has_conflict"] is False
    assert b2.json()["conflicts"] == []

    # 겹침(10:30~11:30) -> 2건 충돌 반환
    b3 = await api_client.post(
        "/api/time-blocks",
        headers=alice,
        json={
            "title": "긴급 고객 콜",
            "start_at": "2026-12-02T10:30:00+09:00",
            "end_at": "2026-12-02T11:30:00+09:00",
        },
    )
    assert b3.status_code == 201
    assert b3.json()["has_conflict"] is True
    assert len(b3.json()["conflicts"]) == 2


@pytest.mark.asyncio
async def test_bulk_confirm_and_six_way_concurrent_resolve_atomicity(api_client: httpx.AsyncClient) -> None:
    alice = {"X-User-Id": "demo-alice"}
    bob = {"X-User-Id": "demo-bob"}

    for idx in range(3):
        resp = await api_client.post(
            "/api/tasks",
            headers=alice,
            json={"title": f"중요 백엔드 작업 {idx + 1}", "priority": "HIGH", "estimated_minutes": 45},
        )
        assert resp.status_code == 201

    clear_resp = await api_client.post(
        "/api/tasks/bulk-clear",
        headers=alice,
        json={"include_unfinished": True, "reason": "스프린트 리셋"},
    )
    assert clear_resp.status_code == 200
    clear_data = clear_resp.json()
    assert clear_data["deleted_count"] == 0
    assert clear_data["requires_confirmation"] is True
    conf_id = clear_data["confirmation"]["id"]
    assert clear_data["confirmation"]["status"] == "PENDING"

    bob_attempt = await api_client.post(
        f"/api/confirmations/{conf_id}/resolve",
        headers=bob,
        json={"decision": "approve"},
    )
    assert bob_attempt.status_code == 403

    responses = await asyncio.gather(
        *[
            api_client.post(
                f"/api/confirmations/{conf_id}/resolve",
                headers=alice,
                json={"decision": "approve"},
            )
            for _ in range(6)
        ]
    )
    status_codes = sorted(r.status_code for r in responses)
    assert status_codes == [200, 409, 409, 409, 409, 409]

    remaining = (await api_client.get("/api/tasks", headers=alice)).json()
    assert remaining == []


@pytest.mark.asyncio
async def test_bulk_confirm_reject_preserves_tasks_and_sse_briefing_streams(api_client: httpx.AsyncClient) -> None:
    alice = {"X-User-Id": "demo-alice"}

    for idx in range(3):
        await api_client.post(
            "/api/tasks",
            headers=alice,
            json={"title": f"유지해야 할 할일 {idx + 1}", "priority": "MEDIUM", "estimated_minutes": 30},
        )

    clear_resp = await api_client.post(
        "/api/tasks/bulk-clear",
        headers=alice,
        json={"include_unfinished": True},
    )
    conf_id = clear_resp.json()["confirmation"]["id"]

    rejected = await api_client.post(
        f"/api/confirmations/{conf_id}/resolve",
        headers=alice,
        json={"decision": "reject"},
    )
    assert rejected.status_code == 200
    assert rejected.json()["status"] == "REJECTED"
    assert len((await api_client.get("/api/tasks", headers=alice)).json()) == 3

    async with api_client.stream(
        "POST",
        "/api/agent/briefing/stream",
        headers=alice,
        json={"focus_date": "2026-12-02"},
    ) as stream_resp:
        assert stream_resp.status_code == 200
        assert "text/event-stream" in stream_resp.headers["content-type"]
        raw_stream = (await stream_resp.aread()).decode("utf-8")

    assert "event: token" in raw_stream
    assert "event: summary" in raw_stream
    assert "event: done" in raw_stream


@pytest.mark.asyncio
async def test_f07_briefing_stream_empty_focus_date_returns_zero_blocks(api_client: httpx.AsyncClient) -> None:
    alice = {"X-User-Id": "demo-alice"}

    created = await api_client.post(
        "/api/time-blocks",
        headers=alice,
        json={
            "title": "12월 2일 일정",
            "start_at": "2026-12-02T09:00:00+09:00",
            "end_at": "2026-12-02T10:30:00+09:00",
        },
    )
    assert created.status_code == 201

    # 일정이 없는 2026-12-03 조회 -> block_count == 0 이어야 함
    async with api_client.stream(
        "POST",
        "/api/agent/briefing/stream",
        headers=alice,
        json={"focus_date": "2026-12-03"},
    ) as empty_resp:
        assert empty_resp.status_code == 200
        empty_raw = (await empty_resp.aread()).decode("utf-8")

    empty_summary = _extract_sse_summary(empty_raw)
    assert empty_summary["focus_date"] == "2026-12-03"
    assert empty_summary["block_count"] == 0
    assert empty_summary["conflict_count"] == 0

    # 일정이 있는 2026-12-02 조회 -> block_count == 1
    async with api_client.stream(
        "POST",
        "/api/agent/briefing/stream",
        headers=alice,
        json={"focus_date": "2026-12-02"},
    ) as busy_resp:
        assert busy_resp.status_code == 200
        busy_raw = (await busy_resp.aread()).decode("utf-8")

    busy_summary = _extract_sse_summary(busy_raw)
    assert busy_summary["focus_date"] == "2026-12-02"
    assert busy_summary["block_count"] == 1


@pytest.mark.asyncio
async def test_f08_max_length_200_char_goal_title_decomposes_safely(api_client: httpx.AsyncClient) -> None:
    alice = {"X-User-Id": "demo-alice"}

    for long_title in ("x" * 200, "가" * 200):
        resp = await api_client.post(
            "/api/goals/decompose",
            headers=alice,
            json={
                "goal_title": long_title,
                "target_date": "2027-01-15",
                "daily_focus_hours": 4.0,
            },
        )
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert data["goal_title"] == long_title
        assert len(data["tasks"]) >= 3
        for task in data["tasks"]:
            assert 1 <= len(task["title"]) <= 200
