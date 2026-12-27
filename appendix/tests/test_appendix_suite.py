"""V15 선택 심화 부록 통합 테스트 스위트 (FastAPI 하드닝 · Alembic 무중단 마이그레이션 · Streamlit AppTest)."""

from __future__ import annotations

import os
from pathlib import Path

import httpx
import psycopg
import pytest
from alembic import command
from alembic.config import Config
from streamlit.testing.v1 import AppTest

from appendix_lab import SQLiteRecursiveGraphStore, get_appendix_root, get_postgres_uri
from hardened_care_api import create_hardened_app, settle_actual_usage


def test_prod_mode_requires_explicit_jwt_secret(monkeypatch):
    monkeypatch.delenv("CARE_JWT_SECRET", raising=False)
    monkeypatch.delenv("CARE_DEMO_MODE", raising=False)
    with pytest.raises(RuntimeError, match="CARE_JWT_SECRET"):
        create_hardened_app(demo_mode=False)


@pytest.mark.asyncio
async def test_hardened_jwt_rbac_refresh_rotation_and_rfc9457():
    app = create_hardened_app(demo_mode=True)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        # 1) X-User-Id 평문 헤더 401 & Pydantic 검증 실패 422 모두 RFC 9457(application/problem+json) 확인
        unauth = await client.get("/api/threads/th_alice_01", headers={"X-User-Id": "user_alice"})
        assert unauth.status_code == 401
        assert unauth.headers["content-type"].startswith("application/problem+json")

        bad_schema = await client.post("/auth/login", json={"user_id": "user_alice"})
        assert bad_schema.status_code == 422
        assert bad_schema.headers["content-type"].startswith("application/problem+json")

        # 2) Argon2id 정상 로그인 → Access JWT + HttpOnly Refresh 쿠키 발급
        login_alice = await client.post("/auth/login", json={"user_id": "user_alice", "password": "AliceSafe#2027!"})
        assert login_alice.status_code == 200
        alice_token = login_alice.json()["access_token"]
        old_refresh = login_alice.cookies.get("refresh_token")
        assert old_refresh

        # Refresh 토큰을 Bearer 헤더로 오용하거나 Access 토큰을 Refresh 쿠키로 오용 시 500 대신 401 차단
        wrong_bearer = await client.get("/api/threads/th_alice_01", headers={"Authorization": f"Bearer {old_refresh}"})
        assert wrong_bearer.status_code == 401
        wrong_cookie = await client.post("/auth/refresh", headers={"Cookie": f"refresh_token={alice_token}"})
        assert wrong_cookie.status_code == 401

        # 3) 본인 스레드 200, 타 고객(Bob) 403, 감사자(auditor) 200
        ok_th = await client.get("/api/threads/th_alice_01", headers={"Authorization": f"Bearer {alice_token}"})
        assert ok_th.status_code == 200

        login_bob = await client.post("/auth/login", json={"user_id": "user_bob", "password": "BobSafe#2027!"})
        bob_token = login_bob.json()["access_token"]
        forbid_bob = await client.get("/api/threads/th_alice_01", headers={"Authorization": f"Bearer {bob_token}"})
        assert forbid_bob.status_code == 403

        login_auditor = await client.post("/auth/login", json={"user_id": "auditor_kim", "password": "AuditSafe#2027!"})
        auditor_token = login_auditor.json()["access_token"]
        ok_audit = await client.get("/api/audit/finops", headers={"Authorization": f"Bearer {auditor_token}"})
        assert ok_audit.status_code == 200

        # 4) Refresh 회전 후 구 토큰 재사용(탈취 시뮬레이션) → 패밀리 폐기 시 기존 발급된 Access 토큰까지 즉시 401 무효화!
        rot1 = await client.post("/auth/refresh", headers={"Cookie": f"refresh_token={old_refresh}"})
        assert rot1.status_code == 200
        new_access = rot1.json()["access_token"]
        rotated_cookie = rot1.cookies.get("refresh_token")

        replay = await client.post("/auth/refresh", headers={"Cookie": f"refresh_token={old_refresh}"})
        assert replay.status_code == 401
        assert replay.json()["type"].endswith("/refresh-reuse-detected")

        after_revoke_refresh = await client.post("/auth/refresh", headers={"Cookie": f"refresh_token={rotated_cookie}"})
        after_revoke_access = await client.get("/api/threads/th_alice_01", headers={"Authorization": f"Bearer {new_access}"})
        assert after_revoke_refresh.status_code == 401 and after_revoke_access.status_code == 401


@pytest.mark.asyncio
async def test_quota_429_chunked_413_order_ownership_and_idempotency():
    app = create_hardened_app(demo_mode=True)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        login = await client.post("/auth/login", json={"user_id": "user_alice", "password": "AliceSafe#2027!"})
        hdrs = {"Authorization": f"Bearer {login.json()['access_token']}"}

        # 1) Content-Length 없는 스트리밍 청크 20KB 전송 시에도 413 차단
        async def chunked_huge():
            for _ in range(10):
                yield b"X" * 2048

        r_413 = await client.post("/auth/login", content=chunked_huge(), headers={"Content-Type": "application/json"})
        assert r_413.status_code == 413

        # 2) SSE 스트리밍 스레드 소유권 검사 및 서버 측 토큰/달러 예산 429 차단
        sse1 = await client.post("/api/chat/stream", headers=hdrs, json={"thread_id": "th_alice_01", "message": "보냉백 회수 일정 알려주세요", "max_output_tokens": 280})
        assert sse1.status_code == 200 and sse1.headers.get("x-accel-buffering") == "no"

        capped = await client.post("/api/chat/stream", headers=hdrs, json={"thread_id": "th_alice_01", "message": "추가 대량 요약 요청", "max_output_tokens": 280})
        assert capped.status_code == 429 and int(capped.headers["Retry-After"]) >= 1

        # 실측 토큰 사후 정산 도우미 동작 확인
        settled = settle_actual_usage(app.state.sec, "user_alice", capped.json()["settlement_date"], reserved_tokens=300, actual_tokens=95)
        assert settled["tokens_used"] < 500

        # 3) 타인 주문(ORD-102, Bob 소유) 환불 시도 403 차단 + 본인 주문(ORD-101) Idempotency-Key 재생
        idem_hdrs = {**hdrs, "Idempotency-Key": "idem-refund-2027-001"}
        forbid_ord = await client.post("/api/refunds", headers=idem_hdrs, json={"order_id": "ORD-102", "amount_krw": 9000, "reason": "타인주문"})
        assert forbid_ord.status_code == 403

        r1 = await client.post("/api/refunds", headers=idem_hdrs, json={"order_id": "ORD-101", "amount_krw": 9000, "reason": "해동"})
        r2 = await client.post("/api/refunds", headers=idem_hdrs, json={"order_id": "ORD-101", "amount_krw": 9000, "reason": "해동"})
        assert r1.status_code == 200 and r1.json()["refund_tx_id"] == r2.json()["refund_tx_id"]
        assert r2.headers.get("X-Idempotent-Replayed") == "true"


def test_alembic_expand_legacy_insert_and_contract_on_postgres():
    app_root = get_appendix_root()
    schema = "appendix_alembic_pytest"
    pg_uri = get_postgres_uri()
    with psycopg.connect(pg_uri, autocommit=True) as conn:
        conn.execute(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')

    os.environ["APPENDIX_ALEMBIC_SCHEMA"] = schema
    cfg = Config(str(app_root / "alembic.ini"))
    cfg.set_main_option("script_location", str(app_root / "alembic"))

    command.upgrade(cfg, "0002_expand")
    # 0002 백필 직후 아직 살아 있던 구버전 API 서버가 새 컬럼 없이 INSERT한 상황 재현
    with psycopg.connect(pg_uri, autocommit=True) as conn:
        conn.execute(f"INSERT INTO \"{schema}\".settlement_orders (order_id, customer_id, amount_krw) VALUES ('ORD-103', 'user_legacy', 19000)")

    # 0003_contract가 잔여 NULL을 최종 재백필한 뒤 NOT NULL 제약을 성공적으로 거는지 검증
    command.upgrade(cfg, "0003_contract")
    with psycopg.connect(pg_uri) as conn:
        rows = conn.execute(f'SELECT order_id, currency, amount_minor FROM "{schema}".settlement_orders ORDER BY order_id').fetchall()
        assert rows == [("ORD-101", "KRW", 28500), ("ORD-102", "KRW", 64000), ("ORD-103", "KRW", 19000)]

    command.downgrade(cfg, "0001_initial")
    command.upgrade(cfg, "head")


def test_multimodal_office_voice_studio_apptest_persistence():
    studio_path = Path(get_appendix_root() / "apps" / "multimodal_office_voice_studio.py")
    at = AppTest.from_file(str(studio_path), default_timeout=20)
    at.run()
    assert not at.exception
    at.button(key="run_stream_btn").click().run()
    assert not at.exception
    # 다른 위젯(문서 선택)을 바꿔 Rerun해도 직전 스트리밍 답변이 화면에 그대로 유지되는지 검증
    at.selectbox(key="doc_kind").select("운영브리핑.pptx").run()
    assert not at.exception
    assert any("D+1 영업일" in m.value for m in at.markdown)


def test_sqlite_recursive_graph_store_cycle_guard_and_seed_search():
    store = SQLiteRecursiveGraphStore()
    store.init_schema(reset=True)
    nodes = [
        {"node_type": "Company", "name": "네오소재", "summary": "양극재 원재료 공급"},
        {"node_type": "Part", "name": "양극재 분말", "summary": "배터리 핵심 원재료"},
        {"node_type": "Part", "name": "고밀도 배터리셀", "summary": "전기차 배터리셀"},
        {"node_type": "Product", "name": "EV-Pro 2027", "summary": "플래그십 전기 SUV"},
    ]
    vecs = [[1.0, 0.0, 0.0], [0.8, 0.2, 0.0], [0.2, 0.8, 0.0], [0.0, 0.0, 1.0]]
    edges = [
        ("네오소재", "SUPPLIES", "양극재 분말", "DOC-1"),
        ("양극재 분말", "USED_IN", "고밀도 배터리셀", "DOC-2"),
        ("고밀도 배터리셀", "USED_IN", "EV-Pro 2027", "DOC-3"),
        ("고밀도 배터리셀", "RECYCLES_TO", "양극재 분말", "DOC-4"),
    ]
    store.upsert_nodes(nodes, vecs)
    store.upsert_edges(edges)

    seeds = store.vector_seed_search([1.0, 0.0, 0.0], top_k=1)
    assert seeds[0]["name"] == "네오소재"

    cycle_paths = store.recursive_multihop(["양극재 분말"], max_hops=5)
    assert len(cycle_paths) == 2
    assert all(len(p["path_nodes"]) == len(set(p["path_nodes"])) for p in cycle_paths)
