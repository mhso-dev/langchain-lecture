"""Offline regressions for streaming PII chunk boundaries, heartbeat cleanup, and allocation guards."""
import asyncio
import importlib.util
import json
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from langchain_core.messages import AIMessageChunk
from langchain_lecture.post_mid_db import KoreanPIIStreamMasker, mask_korean_pii

ROOT = Path(__file__).resolve().parents[1]


def notebook_code(unit: str, name: str, marker: str) -> str:
    notebook = json.loads(next((ROOT / "notebooks" / unit).glob(name)).read_text(encoding="utf-8"))
    return next(
        "".join(c["source"])
        for c in notebook["cells"]
        if c["cell_type"] == "code" and marker in "".join(c["source"])
    )


def test_all_chunk_boundaries_and_bounded_buffer() -> None:
    samples = [
        "010-1234-5678",
        "900101-1234567",
        "1234-5678-9012-3456",
        "x010-1234-5678z",
        "010-1234-56789",
        "x" * 60 + " 010-1234-5678 " + "z" * 80,
    ]
    for sample in samples:
        for i in range(len(sample) + 1):
            for j in range(i, len(sample) + 1):
                masker = KoreanPIIStreamMasker()
                result = "".join(masker.feed(c) for c in (sample[:i], sample[i:j], sample[j:]))
                result += masker.flush()
                assert result == mask_korean_pii(sample)
                assert masker.flush() == ""
    masker = KoreanPIIStreamMasker()
    text = "hello 010-1234-5678! 900101-1234567 1234-5678-9012-3456 " * 100
    pieces = []
    for char in text:
        pieces.append(masker.feed(char))
        assert len(masker._buffer) <= 39
    assert "".join(pieces) + masker.flush() == mask_korean_pii(text)


@pytest.mark.asyncio
async def test_borrow_tx_conn_cleanup_after_failure_and_cancel() -> None:
    ns = {"asynccontextmanager": asynccontextmanager}
    exec(notebook_code("unit-11", "06_*.ipynb", "async def borrow_tx_conn"), ns)
    borrow_tx_conn = ns["borrow_tx_conn"]
    state = {"active_conns": 0, "active_txs": 0, "rollbacks": 0}

    class FakeConn:
        @asynccontextmanager
        async def transaction(self):
            state["active_txs"] += 1
            try:
                yield self
            except BaseException:
                state["rollbacks"] += 1
                raise
            finally:
                state["active_txs"] -= 1

    class FakePool:
        @asynccontextmanager
        async def connection(self):
            state["active_conns"] += 1
            try:
                yield FakeConn()
            finally:
                state["active_conns"] -= 1

    pool = FakePool()
    baseline = set(asyncio.all_tasks())

    with pytest.raises(ValueError):
        async with borrow_tx_conn(pool):
            await asyncio.sleep(0)
            raise ValueError("injected")
    assert state == {"active_conns": 0, "active_txs": 0, "rollbacks": 1}

    async def hold_conn() -> None:
        async with borrow_tx_conn(pool):
            await asyncio.sleep(10)

    task = asyncio.create_task(hold_conn())
    await asyncio.sleep(0)
    assert state["active_conns"] == 1 and state["active_txs"] == 1
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert state == {"active_conns": 0, "active_txs": 0, "rollbacks": 2}
    assert set(asyncio.all_tasks()) == baseline


def test_allocation_rejects_invalid_totals() -> None:
    ns: dict = {}
    exec(notebook_code("unit-15", "ui_09_*.ipynb", "def evaluate_project_allocation"), ns)
    evaluate = ns["evaluate_project_allocation"]
    for plan in (
        {},
        {"frontend_ui": 0},
        {"frontend_ui": -1, "agent": 249},
        {"agent": 247},
        {"agent": 248.0},
        {"agent": True},
    ):
        with pytest.raises(ValueError):
            evaluate("invalid", plan)
    assert evaluate("valid", {"frontend_ui": 37, "eval_regression": 62, "agent": 149})["verdict"].startswith("PASS")


@pytest.mark.asyncio
async def test_real_sse_producer_masks_split_tokens(monkeypatch: pytest.MonkeyPatch) -> None:
    api_path = ROOT / "apps" / "unit-09" / "care_agent_api.py"
    spec = importlib.util.spec_from_file_location("care_api_w5_test", api_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    snapshot = SimpleNamespace(next=(), tasks=())
    text = "contact 010-1234-5678 and 900101-1234567 and 1234-5678-9012-3456"

    async def chunks(*args, **kwargs):
        for char in text:
            yield "messages", (AIMessageChunk(content=char), {})

    monkeypatch.setattr(mod, "verify_thread_ownership", AsyncMock())
    mod.app.state.db_pool = None
    mod.app.state.db_schema = "care_w5_mock"
    mod.app.state.agent_mode = "deterministic"
    mod.app.state.thread_locks = {}
    mod.app.state.store = SimpleNamespace(aput=AsyncMock())
    mod.app.state.care_agent = SimpleNamespace(astream=chunks, aget_state=AsyncMock(return_value=snapshot))
    response = await mod.chat_stream(mod.ChatStreamRequest(thread_id="w5_test", message="test"), "user_alice")
    events = [json.loads(frame[6:]) async for frame in response.body_iterator]
    assert "".join(e["text"] for e in events if e["type"] == "token") == mask_korean_pii(text)
    assert events[-1]["type"] == "done"
