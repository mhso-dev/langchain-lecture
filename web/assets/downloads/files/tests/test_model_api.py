"""Unit 09 모델 서비스 API(apps/unit-09/model_api.py) 계약 검사 — 모델 키 없이 테스트 더블로 실행합니다."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import httpx
import pytest

API_PATH = Path(__file__).resolve().parents[1] / "apps" / "unit-09" / "model_api.py"
TOKEN = "test-service-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


def _load_module():
    spec = importlib.util.spec_from_file_location("model_api", API_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["model_api"] = mod
    spec.loader.exec_module(mod)
    return mod


model_api = _load_module()


def client_for(app) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://model-api")


def make_app(**engine_kwargs):
    engine = model_api.FakeAnswerEngine(**engine_kwargs)
    return model_api.create_app(engine=engine, token=TOKEN, timeout_seconds=0.2), engine


async def test_health_is_open_and_hides_secrets():
    app, _ = make_app()
    async with client_for(app) as client:
        resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "model": "fake-model", "auth_configured": True, "model_key_configured": True}
    assert TOKEN not in resp.text


async def test_ask_returns_answer_contract():
    app, engine = make_app(reply="7일 안에 반품할 수 있습니다.")
    async with client_for(app) as client:
        resp = await client.post("/api/ask", headers={**AUTH, "X-Request-Id": "req-123"}, json={"question": "  반품 기한은?  "})
    assert resp.status_code == 200
    assert resp.json() == {"answer": "7일 안에 반품할 수 있습니다.", "model": "fake-model", "request_id": "req-123"}
    assert resp.headers["X-Request-Id"] == "req-123"
    assert engine.calls == ["반품 기한은?"]


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}, {"Authorization": f"Basic {TOKEN}"}])
async def test_missing_or_wrong_token_is_401_and_model_not_called(headers):
    app, engine = make_app()
    async with client_for(app) as client:
        resp = await client.post("/api/ask", headers=headers, json={"question": "반품 기한은?"})
    assert resp.status_code == 401
    assert resp.headers["WWW-Authenticate"] == "Bearer"
    assert resp.json()["error"]["code"] == "unauthorized"
    assert engine.calls == []


async def test_server_without_token_fails_closed():
    app = model_api.create_app(engine=model_api.FakeAnswerEngine(), token="")
    async with client_for(app) as client:
        resp = await client.post("/api/ask", headers=AUTH, json={"question": "반품 기한은?"})
        health = await client.get("/health")
    assert resp.status_code == 503
    assert resp.json()["error"]["code"] == "auth_not_configured"
    assert health.json()["auth_configured"] is False


@pytest.mark.parametrize(
    "body",
    [{}, {"question": ""}, {"question": "   "}, {"question": "가" * 2001}, {"question": "반품?", "model": "other"}, {"question": 3}],
)
async def test_bad_body_uses_error_contract(body):
    app, engine = make_app()
    async with client_for(app) as client:
        resp = await client.post("/api/ask", headers=AUTH, json=body)
    assert resp.status_code == 422
    error = resp.json()["error"]
    assert set(error) == {"code", "message", "request_id"}
    assert error["code"] == "invalid_request"
    assert engine.calls == []


async def test_slow_model_becomes_504():
    app, _ = make_app(delay_seconds=1.0)
    async with client_for(app) as client:
        resp = await client.post("/api/ask", headers=AUTH, json={"question": "반품 기한은?"})
    assert resp.status_code == 504
    assert resp.json()["error"]["code"] == "model_timeout"


async def test_model_failure_becomes_502_without_leaking_detail():
    app, _ = make_app(fail=True)
    async with client_for(app) as client:
        resp = await client.post("/api/ask", headers=AUTH, json={"question": "반품 기한은?"})
    assert resp.status_code == 502
    assert resp.json()["error"]["code"] == "model_error"
    assert "테스트 더블" not in resp.text


async def test_missing_model_key_is_503(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app = model_api.create_app(engine=None, token=TOKEN)
    async with client_for(app) as client:
        resp = await client.post("/api/ask", headers=AUTH, json={"question": "반품 기한은?"})
        health = await client.get("/health")
    assert resp.status_code == 503
    assert resp.json()["error"]["code"] == "model_not_configured"
    assert health.json()["model_key_configured"] is False


async def test_openapi_documents_contract():
    app, _ = make_app()
    async with client_for(app) as client:
        spec = (await client.get("/openapi.json")).json()
    ask = spec["paths"]["/api/ask"]["post"]
    assert set(ask["responses"]) >= {"200", "401", "422", "502", "503", "504"}
    assert ask["security"] == [{"HTTPBearer": []}]
    assert spec["components"]["schemas"]["AskRequest"]["required"] == ["question"]
    assert spec["components"]["schemas"]["AskRequest"]["additionalProperties"] is False
    assert "security" not in spec["paths"]["/health"]["get"]


@pytest.mark.parametrize("setting", ["bad", "0", "-1", "nan", "inf"])
def test_invalid_timeout_fails_at_startup(monkeypatch, setting):
    monkeypatch.setenv("MODEL_API_TIMEOUT_SECONDS", setting)
    with pytest.raises(ValueError, match="MODEL_API_TIMEOUT_SECONDS"):
        model_api.create_app()


async def test_blank_secrets_and_unsafe_request_id(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", " ")
    app = model_api.create_app(token="  ")
    async with client_for(app) as client:
        health = await client.get("/health")
        resp = await client.post("/api/ask", headers={**AUTH, "X-Request-Id": "a" * 65}, json={"question": "안녕"})
    assert not health.json()["model_key_configured"] and not health.json()["auth_configured"]
    assert resp.status_code == 503
    assert len(resp.headers["X-Request-Id"]) == 12


@pytest.mark.parametrize("failure,status", [("timeout", 504), ("init", 502), ("empty", 502), ("ok", 200)])
async def test_provider_adapter(monkeypatch, caplog, failure, status):
    from types import SimpleNamespace
    import langchain_openai
    from openai import APITimeoutError

    options = {}

    class StubProvider:
        def __init__(self, **kwargs):
            options.update(kwargs)
            if failure == "init":
                raise ValueError("sensitive-provider-detail")

        async def ainvoke(self, messages):
            if failure == "timeout":
                raise APITimeoutError(request=httpx.Request("POST", "https://example.invalid"))
            return SimpleNamespace(content=" " if failure == "empty" else [{"text": "답변"}])

    monkeypatch.setattr(langchain_openai, "ChatOpenAI", StubProvider)
    monkeypatch.setenv("OPENAI_API_KEY", "offline-test")
    monkeypatch.delenv("MODEL_API_MODEL", raising=False)
    async with client_for(model_api.create_app(token=TOKEN)) as client:
        resp = await client.post("/api/ask", headers=AUTH, json={"question": "질문"})
    assert resp.status_code == status
    assert options["reasoning_effort"] == "none" and options["use_responses_api"] is False
    if status == 200:
        assert resp.json()["answer"] == "답변"
    else:
        assert resp.headers["X-Request-Id"] in caplog.text
        assert "sensitive-provider-detail" not in caplog.text + resp.text
