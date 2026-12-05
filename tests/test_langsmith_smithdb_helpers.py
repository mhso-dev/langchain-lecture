"""nb_helpers LangSmith SmithDB(runs.query) 전환 단위 테스트 (네트워크·API 키 불필요).

    uv run pytest tests/test_langsmith_smithdb_helpers.py -q
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
import inspect
import threading
from types import SimpleNamespace
from typing import Any

import langsmith
from langsmith.types import Run
import pytest

from langchain_lecture import eval_utils, nb_helpers
from langchain_lecture.nb_helpers import (
    _DEFAULT_RUN_SELECTS,
    _is_root,
    fetch_trace_tree,
    print_trace_tree,
    wait_for_roots,
)


def test_default_run_selects_matches_eval_utils() -> None:
    assert list(_DEFAULT_RUN_SELECTS) == list(eval_utils.RUN_SELECT_FIELDS)
    for required in ("END_TIME", "INPUTS", "OUTPUTS", "PARENT_RUN_IDS", "IS_ROOT", "TOTAL_TOKENS"):
        assert required in _DEFAULT_RUN_SELECTS


def test_is_root_and_print_trace_tree_with_smithdb_pydantic_runs(capsys: pytest.CaptureFixture[str]) -> None:
    t0 = datetime(2026, 12, 5, 3, 0, 0, tzinfo=timezone.utc)
    t1 = t0 + timedelta(milliseconds=120)
    t2 = t0 + timedelta(milliseconds=250)
    t3 = t0 + timedelta(milliseconds=800)

    root = Run(
        id="run-root",
        trace_id="run-root",
        name="rag_pipeline",
        run_type="CHAIN",
        status="SUCCESS",
        parent_run_ids=[],
        start_time=t0,
        end_time=t3,
        total_tokens=420,
    )
    mid = Run(
        id="run-mid",
        trace_id="run-root",
        name="context_chain",
        run_type="CHAIN",
        status="SUCCESS",
        parent_run_ids=["run-root"],
        start_time=t1,
        end_time=t2,
    )
    leaf_early = Run(
        id="run-leaf-1",
        trace_id="run-root",
        name="vector_retriever",
        run_type="RETRIEVER",
        status="SUCCESS",
        parent_run_ids=["run-root", "run-mid"],
        start_time=t1,
        end_time=t2,
    )
    leaf_no_start = Run(
        id="run-leaf-2",
        trace_id="run-root",
        name="fallback_retriever",
        run_type="RETRIEVER",
        status="SUCCESS",
        parent_run_ids=["run-mid", "run-root"],
        start_time=None,
        end_time=None,
    )

    # SmithDB Run 스키마에는 단일 parent_run_id 필드가 없음
    assert not hasattr(root, "parent_run_id")
    assert _is_root(root) is True
    assert _is_root(mid) is False
    assert _is_root(leaf_early) is False
    assert _is_root(leaf_no_start) is False

    # 명시적 is_root bool 우선 및 레거시 폴백 확인
    assert _is_root(Run(id="r-exp-false", is_root=False, parent_run_ids=[])) is False
    assert _is_root(Run(id="r-exp-true", is_root=True, parent_run_ids=["run-root"])) is True
    assert _is_root(SimpleNamespace(id="legacy-root", parent_run_id=None)) is True
    assert _is_root(SimpleNamespace(id="legacy-child", parent_run_id="legacy-root")) is False

    # 2단 [root, mid] 및 [mid, root] 순서 동일성 검증
    expected_two = (
        "rag_pipeline (CHAIN) · SUCCESS | 420 tok\n"
        "  └─ context_chain (CHAIN) · SUCCESS\n"
    )
    for pair in ([root, mid], [mid, root]):
        print_trace_tree(pair)
        assert capsys.readouterr().out == expected_two

    # 3단 계층(Root -> 중간 Chain -> 자식 Retriever, start_time=None 포함) 순서 무관 출력 검증
    expected_three = (
        "rag_pipeline (CHAIN) · SUCCESS | 420 tok\n"
        "  └─ context_chain (CHAIN) · SUCCESS\n"
        "    └─ vector_retriever (RETRIEVER) · SUCCESS\n"
        "    └─ fallback_retriever (RETRIEVER) · SUCCESS\n"
    )
    orders = [
        [root, mid, leaf_early, leaf_no_start],
        [leaf_no_start, leaf_early, mid, root],
        [mid, leaf_no_start, root, leaf_early],
    ]
    for seq in orders:
        print_trace_tree(seq)
        assert capsys.readouterr().out == expected_three


async def test_fetch_trace_tree_inside_running_event_loop_uses_smithdb_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # 주피터 노트북과 동일하게 이미 실행 중인 이벤트 루프 안에서 동기 호출 검증
    running_loop = asyncio.get_running_loop()
    assert running_loop.is_running()
    caller_thread = threading.get_ident()

    sig = inspect.signature(fetch_trace_tree)
    assert sig.parameters["retries"].default == 12
    assert sig.parameters["wait"].default == 1.5

    t0 = datetime(2026, 12, 5, 4, 0, 0, tzinfo=timezone.utc)
    t1 = t0 + timedelta(milliseconds=100)
    t2 = t0 + timedelta(milliseconds=500)
    trace_id = "11111111-2222-3333-4444-555555555555"

    pending_root = Run(
        id=trace_id,
        trace_id=trace_id,
        name="rag_chain",
        run_type="CHAIN",
        status="PENDING",
        is_root=True,
        parent_run_ids=[],
        start_time=t0,
        end_time=None,
    )
    done_root = Run(
        id=trace_id,
        trace_id=trace_id,
        name="rag_chain",
        run_type="CHAIN",
        status="SUCCESS",
        is_root=True,
        parent_run_ids=[],
        start_time=t0,
        end_time=t2,
        outputs={"answer": "14일 이내 반품 가능"},
        total_tokens=310,
    )
    done_mid = Run(
        id="mid-span",
        trace_id=trace_id,
        name="retrieve_documents",
        run_type="CHAIN",
        status="SUCCESS",
        is_root=False,
        parent_run_ids=[trace_id],
        start_time=t1,
        end_time=t2,
    )
    done_leaf_no_start = Run(
        id="leaf-span",
        trace_id=trace_id,
        name="chroma_retriever",
        run_type="RETRIEVER",
        status="SUCCESS",
        is_root=False,
        parent_run_ids=[trace_id, "mid-span"],
        start_time=None,
        end_time=t2,
        outputs={"documents": [{"page_content": "반품 기한 14일"}]},
    )

    state: dict[str, Any] = {
        "query_calls": [],
        "worker_threads": [],
        "read_project_calls": [],
        "legacy_calls": 0,
        "async_closed": 0,
        "sync_closed": 0,
    }

    class _FakeAsyncApi:
        async def close(self) -> None:
            state["async_closed"] += 1

    class _FakeRunsResource:
        async def query(self, **kwargs: Any) -> SimpleNamespace:
            # 워커 스레드 내부의 별도 이벤트 루프에서 실행되어야 함
            worker_loop = asyncio.get_running_loop()
            assert worker_loop is not running_loop
            state["worker_threads"].append(threading.get_ident())
            state["query_calls"].append(kwargs)
            if len(state["query_calls"]) == 1:
                return SimpleNamespace(items=[pending_root])
            return SimpleNamespace(items=[done_leaf_no_start, done_mid, done_root])

    class _FakeClient:
        aclose = None

        def __init__(self) -> None:
            self._langsmith_api = _FakeAsyncApi()
            self.runs = _FakeRunsResource()

        def flush(self) -> None:
            return None

        def read_project(self, *, project_name: str | None = None, **_: Any) -> SimpleNamespace:
            state["read_project_calls"].append(project_name)
            return SimpleNamespace(id="proj-smithdb-001")

        def close(self, timeout: float | None = None) -> None:
            state["sync_closed"] += 1

        def __getattr__(self, name: str) -> Any:  # pragma: no cover
            state["legacy_calls"] += 1
            raise AssertionError(f"허용되지 않은 레거시 Client 조회 메서드 호출 금지: {name}")

    monkeypatch.setattr(langsmith, "Client", _FakeClient)
    monkeypatch.setattr(nb_helpers, "_flush_tracers", lambda: None)
    monkeypatch.setattr(nb_helpers, "_local_collector", lambda: (None, lambda: True))

    before = datetime.now(timezone.utc)
    result = fetch_trace_tree(trace_id, project_name="unit03-trace-proj", retries=4, wait=0.01)

    assert state["legacy_calls"] == 0
    assert state["read_project_calls"] == ["unit03-trace-proj"]  # 루프 밖 캐시로 1회만 조회
    assert len(state["query_calls"]) == 2
    assert all(tid != caller_thread for tid in state["worker_threads"])
    assert state["async_closed"] == 2
    assert state["sync_closed"] == 2

    q_kwargs = state["query_calls"][-1]
    assert q_kwargs["project_ids"] == ["proj-smithdb-001"]
    assert q_kwargs["trace_id"] == trace_id
    assert q_kwargs["include_subtree_usage"] is True
    assert q_kwargs["page_size"] == 200
    assert q_kwargs["selects"] == list(_DEFAULT_RUN_SELECTS)
    assert timedelta(days=13, hours=23) <= (before - q_kwargs["min_start_time"]) <= timedelta(days=14, minutes=5)

    # 정렬: Root 우선, 이후 start_time 오름차순, start_time=None은 마지막(TypeError 없음)
    assert [r.id for r in result] == [trace_id, "mid-span", "leaf-span"]


def test_fetch_trace_tree_local_collector_fallback_with_none_start_time(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    t0 = datetime(2026, 12, 5, 5, 0, 0, tzinfo=timezone.utc)
    root = Run(id="local-root", trace_id="local-root", name="root", run_type="CHAIN", parent_run_ids=[], start_time=t0, end_time=t0)
    child_none = Run(id="local-c2", trace_id="local-root", name="c2", run_type="TOOL", parent_run_ids=["local-root"], start_time=None)
    child_dated = Run(id="local-c1", trace_id="local-root", name="c1", run_type="LLM", parent_run_ids=["local-root"], start_time=t0)

    class _DummyCollector:
        active = True

        def query(self, **kwargs: Any) -> SimpleNamespace:
            assert kwargs["trace_id"] == "local-root"
            assert kwargs["include_subtree_usage"] is True
            return SimpleNamespace(items=[child_none, child_dated, root])

    monkeypatch.setattr(nb_helpers, "_flush_tracers", lambda: None)
    monkeypatch.setattr(nb_helpers, "_local_collector", lambda: (_DummyCollector(), lambda: False))

    out = fetch_trace_tree("local-root", retries=2, wait=0.01)
    assert [r.id for r in out] == ["local-root", "local-c1", "local-c2"]


async def test_wait_for_roots_supplies_default_selects_and_subtree_usage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sig = inspect.signature(wait_for_roots)
    assert sig.parameters["retries"].default == 12
    assert sig.parameters["wait"].default == 1.5
    assert sig.parameters["include_subtree_usage"].default is True

    monkeypatch.setattr(nb_helpers, "_flush_tracers", lambda: None)
    now = datetime.now(timezone.utc)

    incomplete = Run(
        id="root-1",
        trace_id="root-1",
        name="mini_rag",
        run_type="CHAIN",
        is_root=True,
        parent_run_ids=[],
        start_time=now,
        end_time=None,
    )
    completed = Run(
        id="root-1",
        trace_id="root-1",
        name="mini_rag",
        run_type="CHAIN",
        is_root=True,
        parent_run_ids=[],
        start_time=now,
        end_time=now + timedelta(seconds=1),
        inputs={"question": "반품 기준은?"},
        outputs={"answer": "14일"},
        total_tokens=256,
    )

    captured_calls: list[dict[str, Any]] = []
    caller_client_closed = False

    class _FakeRuns:
        async def query(self, **kwargs: Any) -> SimpleNamespace:
            captured_calls.append(kwargs)
            if len(captured_calls) == 1:
                return SimpleNamespace(items=[incomplete])
            return SimpleNamespace(items=[completed])

    class _CallerClient:
        def __init__(self) -> None:
            self.runs = _FakeRuns()

        def close(self, *_: Any, **__: Any) -> None:  # pragma: no cover
            nonlocal caller_client_closed
            caller_client_closed = True

    caller_client = _CallerClient()
    roots = await wait_for_roots(
        "hk-toss-unit06-rag-llmops",
        tag="u06_batch_01",
        min_count=1,
        retries=4,
        wait=0.01,
        client=caller_client,
        project_id="proj-u06",
    )

    assert len(roots) == 1 and roots[0].id == "root-1"
    assert len(captured_calls) == 2
    assert caller_client_closed is False  # 외부에서 주입한 client는 닫지 않아야 함

    sent = captured_calls[-1]
    assert sent["project_ids"] == ["proj-u06"]
    assert sent["is_root"] is True
    assert sent["filter"] == 'has(tags, "u06_batch_01")'
    assert sent["include_subtree_usage"] is True
    assert sent["selects"] == list(_DEFAULT_RUN_SELECTS)
    for must_have in ("END_TIME", "INPUTS", "OUTPUTS", "TOTAL_TOKENS"):
        assert must_have in sent["selects"]
