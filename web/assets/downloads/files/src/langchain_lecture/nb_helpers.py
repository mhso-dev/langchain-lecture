"""노트북 공통 도우미(nb_helpers): 초보자 노트북에서 반복되는 보일러플레이트를 1줄로 줄여 주는 함수 모음입니다.

전 단원(Unit 02~11)에서 다음과 같이 1줄로 불러 씁니다.

    from langchain_lecture.nb_helpers import soft_check, decide, load_json_data

제공 기능
- ``soft_check``            : 실제 LLM 출력 검증을 ``assert`` 대신 ✅/⚠️ 한 줄로 출력합니다(노트북이 멈추지 않음).
- ``decide`` / ``decide_many`` / ``make_decision_dict`` : HITL 재개용 ``Command(resume={"decisions": [...]})`` 1줄 생성기.
- ``fetch_trace_tree``      : (동기) 방금 실행한 LangSmith Trace 트리를 조회합니다. ``await`` 없이 씁니다(Unit 03-15).
- ``wait_for_roots``        : (비동기) Root Run이 수집될 때까지 ``await asyncio.sleep``으로 폴링합니다(Unit 06-01~03).
- ``load_course_app``       : ``apps/<unit>/<파일>.py``를 모듈로 불러옵니다(``importlib`` 보일러플레이트 숨김).
- ``sum_input_tokens`` / ``extract_usage`` : 응답·메시지 목록에서 토큰 사용량을 통일된 dict로 계산합니다.
- ``load_json_data`` / ``seed_store_from_json`` : ``data/`` 아래 JSON 시드를 1줄로 읽고 Store에 적재합니다.
- ``start_http_mcp_server`` / ``astart_http_mcp_server`` : Streamable HTTP MCP 서버를 잠시 띄웠다가 자동 종료합니다.
- ``setup_korean_matplotlib`` : macOS · Windows · Linux/Docker 환경의 한글 Matplotlib 폰트를 자동 설정하고 마이너스 기호 깨짐을 방지합니다.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import contextlib
from datetime import datetime, timedelta, timezone
import importlib.util
import inspect
import json
import os
import re
import socket
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Any, AsyncIterator, Iterable, Iterator, Literal, Sequence

from langchain_lecture import get_data_dir, get_project_root

__all__ = [
    "soft_check",
    "soft_check_report",
    "reset_soft_checks",
    "decide",
    "decide_many",
    "make_decision_dict",
    "fetch_trace_tree",
    "print_trace_tree",
    "wait_for_roots",
    "load_course_app",
    "sum_input_tokens",
    "extract_usage",
    "load_json_data",
    "seed_store_from_json",
    "HttpMcpServer",
    "start_http_mcp_server",
    "astart_http_mcp_server",
    "setup_korean_matplotlib",
]

# ---------------------------------------------------------------------------
# 1. soft_check — 실제 LLM 출력 검증용 "부드러운 단언"
# ---------------------------------------------------------------------------

_SOFT_TALLY: dict[str, int] = {"passed": 0, "total": 0}


def soft_check(condition: bool, message: str = "", *, label: str = "검증") -> bool:
    """조건을 검사해 ✅ 통과 또는 ⚠️ 확인 필요 한 줄을 출력하고, 결과(bool)를 돌려줍니다.

    실제 LLM 호출 결과는 실행할 때마다 표현이 조금씩 달라질 수 있습니다(비결정 출력).
    이런 곳에 ``assert``를 쓰면 노트북 전체가 ``AssertionError``로 멈추므로,
    대신 이 함수를 써서 "통과 / 확인 필요"만 알려 주고 다음 셀로 계속 진행합니다.

    ※ 결정론적 로직(날짜 비교, 지표 계산 등)에는 지금처럼 ``assert``를 그대로 쓰세요.

    Args:
        condition: 확인할 조건식 (예: ``"14일" in answer``)
        message: 무엇을 확인했는지 설명하는 한 줄
        label: 출력 맨 앞에 붙일 짧은 이름 (예: ``"Q01 정답 포함"``)

    Returns:
        조건 결과(True/False). ``if not soft_check(...): ...``처럼 분기에도 쓸 수 있습니다.

    Example:
        >>> soft_check("14일" in "반품 기한은 14일입니다", "답변에 14일 포함", label="Q01")
        ✅ [통과] Q01: 답변에 14일 포함
        True
    """
    if isinstance(condition, str):
        raise TypeError(
            "soft_check(condition, message): 첫 번째 인자는 bool 조건식이어야 합니다. "
            "문자열 설명이 먼저 전달되었습니다."
        )
    ok = bool(condition)
    _SOFT_TALLY["total"] += 1
    detail = f"{label}: {message}" if message else label
    if ok:
        _SOFT_TALLY["passed"] += 1
        print(f"✅ [통과] {detail}")
    else:
        print(f"⚠️ [확인 필요 — LLM 비결정 출력] {detail}")
    return ok


def soft_check_report(*, reset: bool = True) -> tuple[int, int]:
    """지금까지 실행한 ``soft_check``의 통과 개수/전체 개수(n/N)를 출력하고 반환합니다.

    셀 마지막 줄에서 호출하면 "이번 셀의 일치율"을 한눈에 볼 수 있습니다.
    ``reset=True``(기본)이면 집계를 0으로 되돌려 다음 셀에서 새로 셉니다.
    """
    passed, total = _SOFT_TALLY["passed"], _SOFT_TALLY["total"]
    print(f"📊 soft_check 일치율: {passed}/{total}" + ("" if passed == total else " (⚠️ 항목은 출력 내용을 직접 읽어 확인하세요)"))
    if reset:
        reset_soft_checks()
    return passed, total


def reset_soft_checks() -> None:
    """``soft_check`` 통과/전체 집계를 0으로 초기화합니다."""
    _SOFT_TALLY["passed"] = 0
    _SOFT_TALLY["total"] = 0


# ---------------------------------------------------------------------------
# 2. decide — HITL(HumanInTheLoopMiddleware) 재개 명령 1줄 생성기
# ---------------------------------------------------------------------------

DecisionType = Literal["approve", "reject", "respond", "edit"]


def make_decision_dict(
    decision_type: DecisionType | str,
    *,
    message: str | None = None,
    edited_name: str | None = None,
    edited_args: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """HITL 결정 1건을 미들웨어가 요구하는 dict 모양으로 만듭니다.

    - ``"approve"`` → ``{"type": "approve"}``
    - ``"reject"``  → ``{"type": "reject", "message": "거절 사유"}`` (message는 선택)
    - ``"respond"`` → ``{"type": "respond", "message": "사람이 대신 답한 내용"}`` (message 필수)
    - ``"edit"``    → ``{"type": "edit", "edited_action": {"name": 도구이름, "args": 수정된인자}}``

    여러 도구 호출을 한 번에 심사할 때는 이 dict를 리스트로 모아 ``decide_many``에 넘기세요.
    """
    kind = str(decision_type).strip().lower()
    if kind == "approve":
        return {"type": "approve"}
    if kind == "reject":
        return {"type": "reject", **({"message": message} if message else {})}
    if kind == "respond":
        if not message:
            raise ValueError("respond 결정에는 사람이 대신 답할 message가 꼭 필요합니다.")
        return {"type": "respond", "message": message}
    if kind == "edit":
        if not edited_name:
            raise ValueError("edit 결정에는 실행할 도구 이름(edited_name)이 꼭 필요합니다.")
        return {"type": "edit", "edited_action": {"name": edited_name, "args": dict(edited_args or {})}}
    raise ValueError(f"알 수 없는 결정 종류입니다: {decision_type!r} (approve / reject / respond / edit 중 하나)")


def decide(
    decision_type: DecisionType | str,
    *,
    message: str | None = None,
    edited_name: str | None = None,
    edited_args: dict[str, Any] | None = None,
    count: int = 1,
):
    """HITL로 멈춘 에이전트를 재개하는 ``Command`` 객체를 1줄로 만듭니다.

    Example:
        >>> agent.invoke(decide("approve"), config)                     # 승인
        >>> agent.invoke(decide("reject", message="단순 안내로 전환"), config)  # 거절
        >>> agent.invoke(decide("edit", edited_name="execute_refund_ticket",
        ...                     edited_args={"order_id": "ORD-2026-1001", "requested_krw": 30000}), config)

    Args:
        decision_type: ``"approve"`` · ``"reject"`` · ``"respond"`` · ``"edit"`` 중 하나
        message: reject 사유 또는 respond 답변 내용
        edited_name / edited_args: edit일 때 실제로 실행할 도구 이름과 수정된 인자
        count: 같은 결정을 몇 건의 도구 호출에 똑같이 적용할지(병렬 도구 호출 2건이면 2)

    Returns:
        ``Command(resume={"decisions": [...]})``
    """
    from langgraph.types import Command

    one = make_decision_dict(decision_type, message=message, edited_name=edited_name, edited_args=edited_args)
    return Command(resume={"decisions": [dict(one) for _ in range(max(1, int(count)))]})


def decide_many(*decisions: dict[str, Any] | str):
    """서로 다른 결정 여러 건을 순서대로 묶어 ``Command``로 만듭니다.

    Example:
        >>> decide_many("approve", make_decision_dict("reject", message="한도 초과"))
    """
    from langgraph.types import Command

    items = [make_decision_dict(d) if isinstance(d, str) else dict(d) for d in decisions]
    if not items:
        raise ValueError("결정이 최소 1건은 있어야 합니다.")
    return Command(resume={"decisions": items})


# ---------------------------------------------------------------------------
# 3. LangSmith Trace 조회 — 동기(fetch_trace_tree) / 비동기(wait_for_roots)
# ---------------------------------------------------------------------------

_DEFAULT_RUN_SELECTS: tuple[str, ...] = (
    "ID",
    "NAME",
    "RUN_TYPE",
    "STATUS",
    "START_TIME",
    "END_TIME",
    "LATENCY_SECONDS",
    "ERROR",
    "EXTRA",
    "METADATA",
    "INPUTS",
    "OUTPUTS",
    "PARENT_RUN_IDS",
    "TRACE_ID",
    "IS_ROOT",
    "TOTAL_TOKENS",
    "PROMPT_TOKENS",
    "COMPLETION_TOKENS",
    "TAGS",
)


def _local_collector():
    """eval_utils의 로컬 수집기(HTTP 429 대비 인메모리 Trace 저장소)를 가져옵니다. 없으면 None."""
    try:
        from langchain_lecture import eval_utils as _ev

        return _ev._LOCAL_TRACE_COLLECTOR, _ev.is_langsmith_ingest_active
    except Exception:  # pragma: no cover - 선택 의존성
        return None, (lambda: os.environ.get("LANGSMITH_TRACING", "").lower() == "true")


def _flush_tracers() -> None:
    try:
        from langchain_core.tracers.langchain import wait_for_all_tracers

        wait_for_all_tracers()
    except Exception:
        pass


async def _aclose_langsmith_client(client: Any) -> None:
    """코루틴 종료 전 LangSmith 비동기 HTTP 전송 리소스 및 동기 세션을 안전하게 정리합니다."""
    if client is None:
        return
    async_api = getattr(client, "_langsmith_api", None)
    if async_api is None and "runs" in getattr(client, "__dict__", {}):
        async_api = getattr(client.runs, "_client", None)
    if async_api is not None:
        aclose_fn = getattr(async_api, "close", None) or getattr(async_api, "aclose", None)
        if callable(aclose_fn):
            with contextlib.suppress(Exception):
                res = aclose_fn()
                if inspect.isawaitable(res):
                    await res
    client_aclose = getattr(client, "aclose", None)
    if callable(client_aclose):
        with contextlib.suppress(Exception):
            res = client_aclose()
            if inspect.isawaitable(res):
                await res
    close_fn = getattr(client, "close", None)
    if callable(close_fn):
        with contextlib.suppress(Exception):
            try:
                close_fn(timeout=0)
            except TypeError:
                close_fn()


def _is_root(run: Any) -> bool:
    flag = getattr(run, "is_root", None)
    if isinstance(flag, bool):
        return flag
    parent_run_ids = getattr(run, "parent_run_ids", None)
    if isinstance(parent_run_ids, (list, tuple)):
        return len(parent_run_ids) == 0
    return getattr(run, "parent_run_id", None) is None


def fetch_trace_tree(
    run_id: Any,
    project_name: str | None = None,
    retries: int = 12,
    wait: float = 1.5,
) -> list:
    """(동기 함수) ``run_id``로 실행한 체인의 Trace 트리(Root + 모든 Child Run)를 조회해 리스트로 돌려줍니다.

    ``await`` 없이 쓸 수 있어 Unit 03-15처럼 비동기를 아직 배우지 않은 단계에서도 안전합니다.
    주피터 노트북처럼 이미 이벤트 루프가 실행 중인 환경에서도 충돌하지 않도록,
    원격 조회는 별도 워커 스레드에서 ``await client.runs.query(trace_id=...)``를 실행합니다.

    동작 순서
    1. 백그라운드 전송 대기(``wait_for_all_tracers``)
    2. LangSmith 클라우드 수집이 켜져 있으면 ``await client.runs.query(trace_id=...)``로 조회
       → 꺼져 있거나 결과가 비어 있으면(무료 한도 429 · 오프라인) 현재 파이썬 세션의 로컬 수집기에서 조회
    3. Root Run이 끝날 때(end_time)까지 최대 ``retries``번, ``wait``초 간격으로 다시 시도

    Args:
        run_id: ``config={"run_id": run_id}``로 넘겼던 UUID (문자열도 가능)
        project_name: LangSmith 프로젝트 이름(생략 시 환경변수 ``LANGSMITH_PROJECT`` 또는 ``"default"``)
        retries: 최대 재시도 횟수 (실시간 SmithDB 색인 지연을 고려해 기본 12회)
        wait: 재시도 사이 대기 시간(초, 기본 1.5초)

    Returns:
        시작 시각 순으로 정렬된 Run 목록(첫 원소가 보통 Root). 찾지 못하면 빈 리스트 ``[]``.
    """
    rid = str(run_id)
    project = project_name or os.environ.get("LANGSMITH_PROJECT") or os.environ.get("LANGCHAIN_PROJECT") or "default"
    collector, ingest_active = _local_collector()
    _flush_tracers()

    total_attempts = max(1, int(retries))
    cached_project_id: str | None = None
    runs: list = []

    async def _query_remote_trace() -> list:
        nonlocal cached_project_id
        from langsmith import Client

        client = Client()
        try:
            with contextlib.suppress(Exception):
                client.flush()
            if cached_project_id is None:
                cached_project_id = str(client.read_project(project_name=project).id)
            min_start_time = datetime.now(timezone.utc) - timedelta(days=14)
            page = await client.runs.query(
                project_ids=[cached_project_id],
                trace_id=rid,
                min_start_time=min_start_time,
                include_subtree_usage=True,
                selects=list(_DEFAULT_RUN_SELECTS),
                page_size=200,
            )
            return list(page.items)
        finally:
            await _aclose_langsmith_client(client)

    def _run_remote_query_sync() -> list:
        return asyncio.run(_query_remote_trace())

    with contextlib.ExitStack() as stack:
        pool: concurrent.futures.ThreadPoolExecutor | None = None
        for attempt in range(total_attempts):
            runs = []
            if ingest_active():
                if pool is None:
                    pool = stack.enter_context(concurrent.futures.ThreadPoolExecutor(max_workers=1))
                try:
                    runs = pool.submit(_run_remote_query_sync).result()
                except Exception:
                    runs = []
            if not runs and collector is not None and getattr(collector, "active", False):
                with contextlib.suppress(Exception):
                    runs = list(collector.query(trace_id=rid, include_subtree_usage=True, page_size=200).items)
            root = next((r for r in runs if _is_root(r)), None)
            if root is not None and getattr(root, "end_time", None) is not None:
                break
            if attempt < total_attempts - 1:
                time.sleep(wait)

    return sorted(
        runs,
        key=lambda r: (not _is_root(r), getattr(r, "start_time", None) is None, getattr(r, "start_time", None)),
    )


def print_trace_tree(runs: Sequence[Any]) -> None:
    """``fetch_trace_tree`` 결과를 들여쓰기 트리로 보기 좋게 출력합니다(이름 · 종류 · 상태 · 토큰)."""
    if not runs:
        print("(조회된 Trace가 없습니다 — LangSmith 키 또는 로컬 수집 상태를 확인하세요)")
        return
    run_by_id: dict[str, Any] = {str(getattr(r, "id", "")): r for r in runs}
    ids = set(run_by_id)
    by_parent: dict[str | None, list[Any]] = {}
    for r in runs:
        rid = str(getattr(r, "id", ""))
        raw_parent = getattr(r, "parent_run_id", None)
        parent: str | None = None
        if raw_parent is not None and str(raw_parent) in ids and str(raw_parent) != rid:
            parent = str(raw_parent)
        else:
            ancestors = getattr(r, "parent_run_ids", None)
            if ancestors:
                candidates = [
                    str(cand_id)
                    for cand_id in ancestors
                    if cand_id is not None and str(cand_id) in ids and str(cand_id) != rid
                ]
                if candidates:
                    parent = max(
                        candidates,
                        key=lambda cand_id: len(getattr(run_by_id[cand_id], "parent_run_ids", None) or ()),
                    )
        by_parent.setdefault(parent, []).append(r)

    visited: set[str] = set()

    def _walk(parent: str | None, depth: int) -> None:
        children = sorted(
            by_parent.get(parent, []),
            key=lambda x: (getattr(x, "start_time", None) is None, getattr(x, "start_time", None)),
        )
        for r in children:
            raw_id = getattr(r, "id", None)
            if raw_id is not None:
                sid = str(raw_id)
                if sid in visited:
                    continue
                visited.add(sid)
            tok = getattr(r, "total_tokens", None)
            tok_s = f" | {tok} tok" if tok else ""
            status = getattr(r, "status", None) or "?"
            print(f"{'  ' * depth}{'└─ ' if depth else ''}{r.name} ({r.run_type}) · {status}{tok_s}")
            _walk(str(r.id), depth + 1)

    _walk(None, 0)


async def wait_for_roots(
    project_name: str,
    *,
    tag: str | None = None,
    min_count: int = 1,
    retries: int = 12,
    wait: float = 1.5,
    client: Any = None,
    project_id: str | None = None,
    filter: str | None = None,
    min_start_time: Any = None,
    selects: Sequence[str] | None = None,
    include_subtree_usage: bool = True,
    require_end_time: bool = True,
    page_size: int = 20,
) -> list:
    """(비동기 함수) LangSmith에 Root Run이 ``min_count``건 이상 수집될 때까지 기다렸다가 목록을 돌려줍니다.

    ``async def`` 안에서는 절대 ``time.sleep``을 쓰지 않고 ``await asyncio.sleep(wait)``으로 기다립니다
    (``time.sleep``은 이벤트 루프 전체를 멈춰 백그라운드 전송까지 막습니다).

    Example:
        >>> roots = await wait_for_roots(PROJECT_NAME, tag=query_tag, min_count=3,
        ...                              client=ls_client, project_id=PROJECT_ID, min_start_time=MIN_START)

    Args:
        project_name: LangSmith 프로젝트 이름
        tag: 이 태그가 붙은 Root Run만 찾습니다(``filter``보다 간단한 방법)
        min_count: 최소 몇 건이 모여야 멈출지
        retries / wait: 최대 재시도 횟수(기본 12회)와 재시도 간격(기본 1.5초)
        client: ``configure_langsmith_session``이 돌려준 ``ls_client`` (생략 시 새로 생성)
        project_id: 프로젝트 ID (생략 시 이름으로 조회, 실패하면 로컬 규칙으로 계산)
        filter: LangSmith 필터 문자열(지정하면 ``tag``보다 우선)
        min_start_time / selects / page_size: ``runs.query``에 전달할 선택 인자(``selects`` 생략 시 기본 필수 필드 자동 지정)
        include_subtree_usage: 하위 Span 토큰 사용량을 Root에 합산할지 여부(기본 ``True``)
        require_end_time: True면 모든 Root가 종료(end_time)되어야 완료로 봅니다
    """
    owns_client = client is None
    if owns_client:
        from langsmith import Client

        client = Client()
    try:
        if project_id is None:
            try:
                project_id = str(client.read_project(project_name=project_name).id)
            except Exception:
                import uuid

                project_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"langsmith:{project_name}"))

        effective_selects = list(selects) if selects is not None else list(_DEFAULT_RUN_SELECTS)
        query_kwargs: dict[str, Any] = {
            "project_ids": [project_id],
            "is_root": True,
            "include_subtree_usage": include_subtree_usage,
            "selects": effective_selects,
            "page_size": page_size,
        }
        flt = filter or (f'has(tags, "{tag}")' if tag else None)
        if flt:
            query_kwargs["filter"] = flt
        if min_start_time is not None:
            query_kwargs["min_start_time"] = min_start_time

        _flush_tracers()
        total_attempts = max(1, int(retries))
        roots: list = []
        for attempt in range(total_attempts):
            try:
                page = await client.runs.query(**query_kwargs)
                roots = list(page.items)
            except Exception:
                roots = []
            done = len(roots) >= min_count and (not require_end_time or all(getattr(r, "end_time", None) for r in roots))
            if done:
                break
            if attempt < total_attempts - 1:
                await asyncio.sleep(wait)
        return roots
    finally:
        if owns_client:
            await _aclose_langsmith_client(client)


# ---------------------------------------------------------------------------
# 4. load_course_app — apps/<unit>/<파일>.py 모듈 불러오기
# ---------------------------------------------------------------------------

_DEFAULT_APP_FILES: dict[str, str] = {
    "unit-04": "01_workflow_inspector.py",
    "unit-05": "01_langgraph_rag_app.py",
    "unit-07": "mcp_care_server.py",
    "unit-09": "care_agent_api.py",
}


def load_course_app(unit_slug: str, filename: str | None = None, *, alias: str | None = None, reload: bool = False) -> ModuleType:
    """``apps/<unit_slug>/<filename>`` 파이썬 파일을 모듈로 불러옵니다.

    파일 이름이 숫자로 시작하거나(``01_workflow_inspector.py``) 패키지가 아니어서 ``import``로 못 부르는
    실습 앱도 이 함수 한 줄이면 됩니다. 내부적으로 ``importlib.util``을 쓰지만 초보자는 몰라도 됩니다.

    Example:
        >>> care_api = load_course_app("unit-09")                       # apps/unit-09/care_agent_api.py
        >>> inspector = load_course_app("unit-04", "01_workflow_inspector.py")

    Args:
        unit_slug: ``"unit-09"``처럼 apps/ 아래 폴더 이름 (``"09"``나 ``9``도 허용)
        filename: 불러올 파일 이름(생략 시 단원 기본 앱 또는 폴더에 하나뿐인 .py 파일)
        alias: ``sys.modules``에 등록할 모듈 이름(생략 시 파일 이름으로 자동 생성)
        reload: True면 이미 불러온 모듈이 있어도 다시 실행합니다

    Returns:
        불러온 모듈 객체 (예: ``care_api.app``, ``inspector.run_chaining_workflow``)
    """
    slug = str(unit_slug).strip()
    if not slug.startswith("unit-"):
        slug = f"unit-{slug.zfill(2)}" if slug.isdigit() else f"unit-{slug}"
    app_dir = get_project_root() / "apps" / slug
    if not app_dir.is_dir():
        raise FileNotFoundError(f"앱 폴더가 없습니다: {app_dir}")

    if filename is None:
        filename = _DEFAULT_APP_FILES.get(slug)
        if filename is None:
            candidates = sorted(p.name for p in app_dir.glob("*.py") if not p.name.startswith("_"))
            if len(candidates) != 1:
                raise ValueError(f"{slug}에 .py 파일이 {len(candidates)}개 있습니다. filename을 지정하세요: {candidates}")
            filename = candidates[0]
    path = app_dir / filename
    if path.suffix != ".py":
        path = path.with_suffix(".py")
    if not path.exists():
        raise FileNotFoundError(f"앱 파일이 없습니다: {path}")

    mod_name = alias or ("course_app_" + re.sub(r"\W", "_", f"{slug}_{path.stem}"))
    if not reload and mod_name in sys.modules:
        return sys.modules[mod_name]
    spec = importlib.util.spec_from_file_location(mod_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"모듈 스펙을 만들 수 없습니다: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(mod_name, None)
        raise
    return module


# ---------------------------------------------------------------------------
# 5. 토큰 사용량 통일 헬퍼
# ---------------------------------------------------------------------------


def _usage_from_one(obj: Any) -> tuple[int, int, int]:
    """응답 객체 1개에서 (입력, 출력, 합계) 토큰을 꺼냅니다. 모르는 모양이면 (0, 0, 0)."""
    if obj is None:
        return 0, 0, 0
    # (a) LangChain AIMessage.usage_metadata / dict 형태 usage
    um = getattr(obj, "usage_metadata", None)
    if um is None and isinstance(obj, dict) and ("input_tokens" in obj or "prompt_tokens" in obj):
        um = obj
    if isinstance(um, dict) and um:
        i = int(um.get("input_tokens", um.get("prompt_tokens", 0)) or 0)
        o = int(um.get("output_tokens", um.get("completion_tokens", 0)) or 0)
        t = int(um.get("total_tokens", 0) or 0) or (i + o)
        return i, o, t
    # (b) OpenAI SDK 응답(Responses API: input/output_tokens · Chat Completions: prompt/completion_tokens)
    u = getattr(obj, "usage", None)
    if u is not None:
        if isinstance(u, dict):
            return _usage_from_one(u)
        i = int(getattr(u, "input_tokens", None) or getattr(u, "prompt_tokens", None) or 0)
        o = int(getattr(u, "output_tokens", None) or getattr(u, "completion_tokens", None) or 0)
        t = int(getattr(u, "total_tokens", None) or 0) or (i + o)
        return i, o, t
    # (c) LangChain 원시 응답 메타데이터(response_metadata["token_usage"])
    rm = getattr(obj, "response_metadata", None)
    if isinstance(rm, dict) and isinstance(rm.get("token_usage"), dict):
        return _usage_from_one(rm["token_usage"])
    return 0, 0, 0


def extract_usage(response_or_messages: Any) -> dict[str, int]:
    """어떤 모양의 응답이든 토큰 사용량을 ``{"input_tokens", "output_tokens", "total_tokens"}``로 통일해 돌려줍니다.

    지원하는 입력
    - OpenAI Responses API 응답(``client.responses.create/parse`` 결과)
    - OpenAI Chat Completions 응답(``prompt_tokens`` / ``completion_tokens``)
    - LangChain ``AIMessage``(``usage_metadata``) 1개 또는 메시지 리스트(합산)
    - ``agent.invoke(...)`` 결과 dict(``{"messages": [...]}``) — 내부 메시지를 합산
    - ``UsageMetadataCallbackHandler().usage_metadata``(``{모델명: {...}}``) — 모델별 합산

    Example:
        >>> extract_usage(resp)          # {'input_tokens': 152, 'output_tokens': 61, 'total_tokens': 213}
    """
    obj = response_or_messages
    if isinstance(obj, dict) and "messages" in obj and isinstance(obj["messages"], (list, tuple)):
        obj = obj["messages"]
    items: Iterable[Any]
    if isinstance(obj, (list, tuple)):
        items = obj
    elif isinstance(obj, dict) and obj and all(isinstance(v, dict) for v in obj.values()) and not (
        "input_tokens" in obj or "prompt_tokens" in obj
    ):
        items = list(obj.values())  # UsageMetadataCallbackHandler.usage_metadata
    else:
        items = [obj]
    tin = tout = ttot = 0
    for it in items:
        i, o, t = _usage_from_one(it)
        tin, tout, ttot = tin + i, tout + o, ttot + t
    return {"input_tokens": tin, "output_tokens": tout, "total_tokens": ttot}


def sum_input_tokens(messages: Sequence[Any] | dict[str, Any]) -> int:
    """메시지 목록(또는 ``{"messages": [...]}``)에 있는 모든 AI 응답의 **입력 토큰** 합계를 돌려줍니다.

    에이전트는 도구를 한 번 부를 때마다 지금까지의 대화 전체를 다시 입력으로 보냅니다.
    그래서 "입력 토큰 합계"가 곧 컨텍스트 비용입니다(Unit 07-11·07-12 단일 vs 서브에이전트 비교).
    """
    return extract_usage(messages)["input_tokens"]


# ---------------------------------------------------------------------------
# 6. data/ JSON 시드 로더
# ---------------------------------------------------------------------------


def load_json_data(rel_path: str | Path) -> Any:
    """``data/`` 폴더 아래 JSON 파일을 읽어 파이썬 객체(dict/list)로 돌려줍니다.

    Example:
        >>> sops = load_json_data("unit-07/sop_catalog_9.json")["sops"]
        >>> items = load_json_data("eval/rag_golden_dataset.json")

    ``"data/unit-07/x.json"``처럼 앞에 ``data/``를 붙여도 됩니다. 확장자 ``.json``은 생략할 수 있습니다.
    """
    rel = Path(str(rel_path).replace("\\", "/"))
    if rel.parts and rel.parts[0] == "data":
        rel = Path(*rel.parts[1:])
    if rel.suffix == "":
        rel = rel.with_suffix(".json")
    path = rel if rel.is_absolute() else get_data_dir() / rel
    if not path.exists():
        raise FileNotFoundError(f"데이터 파일이 없습니다: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def seed_store_from_json(store: Any, items: Sequence[dict[str, Any]]) -> int:
    """``[{"namespace": [...], "key": ..., "value": {...}}, ...]`` 목록을 LangGraph Store에 차례로 ``put``합니다.

    Example:
        >>> coach_store = InMemoryStore()
        >>> seed_store_from_json(coach_store, load_json_data("unit-07/coach_seed.json")["items"])
        4

    Returns:
        적재한 항목 수
    """
    count = 0
    for row in items:
        store.put(tuple(row["namespace"]), row["key"], dict(row["value"]))
        count += 1
    return count


# ---------------------------------------------------------------------------
# 7. Streamable HTTP MCP 서버 임시 기동 컨텍스트 매니저
# ---------------------------------------------------------------------------


@dataclass
class HttpMcpServer:
    """임시로 띄운 MCP 서버 정보(포트 · 접속 URL · 프로세스)."""

    port: int
    url: str
    proc: subprocess.Popen = field(repr=False)


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.2):
            return True
    except OSError:
        return False


def _spawn_mcp(server_path: str | Path, port: int, transport: str, extra_args: Sequence[str]) -> subprocess.Popen:
    path = Path(server_path)
    if not path.is_absolute():
        path = get_project_root() / path
    if not path.exists():
        raise FileNotFoundError(f"MCP 서버 파일이 없습니다: {path}")
    return subprocess.Popen(
        [sys.executable, str(path), "--transport", transport, "--port", str(port), *extra_args],
        env={**os.environ, "MCP_LOG_LEVEL": "ERROR"},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _stop(proc: subprocess.Popen) -> None:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:  # pragma: no cover
        proc.kill()


@contextlib.contextmanager
def start_http_mcp_server(
    server_path: str | Path = "apps/unit-07/mcp_care_server.py",
    *,
    port: int | None = None,
    transport: str = "streamable-http",
    ready_timeout: float = 5.0,
    extra_args: Sequence[str] = (),
) -> Iterator[HttpMcpServer]:
    """(동기 ``with`` 문) Streamable HTTP MCP 서버를 백그라운드로 띄우고, 블록이 끝나면 반드시 종료합니다.

    Example:
        >>> with start_http_mcp_server() as srv:
        ...     print(srv.url)   # http://127.0.0.1:54321/mcp

    비동기 셀(``await``를 쓰는 셀)에서는 ``async with astart_http_mcp_server() as srv:``를 쓰세요.
    """
    port = port or _free_port()
    proc = _spawn_mcp(server_path, port, transport, extra_args)
    try:
        deadline = time.monotonic() + ready_timeout
        while time.monotonic() < deadline and not _port_open(port):
            if proc.poll() is not None:
                raise RuntimeError(f"MCP 서버가 바로 종료되었습니다(exit={proc.returncode}).")
            time.sleep(0.1)
        if not _port_open(port):
            raise TimeoutError(f"{ready_timeout}초 안에 MCP 서버 포트({port})가 열리지 않았습니다.")
        yield HttpMcpServer(port=port, url=f"http://127.0.0.1:{port}/mcp", proc=proc)
    finally:
        _stop(proc)


@contextlib.asynccontextmanager
async def astart_http_mcp_server(
    server_path: str | Path = "apps/unit-07/mcp_care_server.py",
    *,
    port: int | None = None,
    transport: str = "streamable-http",
    ready_timeout: float = 5.0,
    extra_args: Sequence[str] = (),
) -> AsyncIterator[HttpMcpServer]:
    """(비동기 ``async with`` 문) ``start_http_mcp_server``의 비동기 버전입니다. 대기에 ``await asyncio.sleep``을 씁니다.

    Example:
        >>> from langchain.mcp import MCPAdapter
        >>> async with astart_http_mcp_server() as srv:
        ...     async with MCPAdapter(srv.url) as adapter:
        ...         tools = await adapter.list_tools()
    """
    port = port or _free_port()
    proc = _spawn_mcp(server_path, port, transport, extra_args)
    try:
        loop = asyncio.get_running_loop()
        deadline = loop.time() + ready_timeout
        while loop.time() < deadline and not _port_open(port):
            if proc.poll() is not None:
                raise RuntimeError(f"MCP 서버가 바로 종료되었습니다(exit={proc.returncode}).")
            await asyncio.sleep(0.1)
        if not _port_open(port):
            raise TimeoutError(f"{ready_timeout}초 안에 MCP 서버 포트({port})가 열리지 않았습니다.")
        yield HttpMcpServer(port=port, url=f"http://127.0.0.1:{port}/mcp", proc=proc)
    finally:
        _stop(proc)


# ---------------------------------------------------------------------------
# 8. 공용 한글 Matplotlib 폰트 설정 헬퍼
# ---------------------------------------------------------------------------

_KOREAN_FONT_CANDIDATES: tuple[str, ...] = (
    "AppleGothic",
    "Apple SD Gothic Neo",
    "Malgun Gothic",
    "NanumGothic",
    "UnDotum",
    "Noto Sans CJK KR",
)


def setup_korean_matplotlib(quiet: bool = True) -> str:
    """운영체제에 설치된 한글 Matplotlib 폰트를 안전하게 탐색해 적용하고 선택된 폰트명을 반환합니다.

    탐색 순서:
    1. macOS: ``AppleGothic`` → ``Apple SD Gothic Neo``
    2. Windows: ``Malgun Gothic``
    3. Linux / Docker: ``NanumGothic`` → ``UnDotum`` → ``Noto Sans CJK KR``

    항상 ``rcParams["axes.unicode_minus"] = False``를 함께 설정해 음수 부호(``-``) 깨짐을 방지하며,
    한글 폰트나 ``matplotlib`` 자체가 설치되어 있지 않아도 예외를 발생시키지 않고 폴백합니다.

    Args:
        quiet: ``False``이면 선택된 폰트 또는 폴백 안내 메시지를 한 줄 출력합니다.

    Returns:
        적용된 폰트명 (한글 폰트 미설치 시 현재/폴백 폰트명, 예: ``"DejaVu Sans"``).
    """
    fallback_font = "DejaVu Sans"
    try:
        import matplotlib
        from matplotlib import font_manager
    except Exception:
        if not quiet:
            print(f"⚠️ matplotlib을 불러올 수 없어 기본 폰트({fallback_font})로 폴백합니다.")
        return fallback_font

    try:
        matplotlib.rcParams["axes.unicode_minus"] = False
    except Exception:
        pass

    installed: dict[str, str] = {}
    try:
        for entry in font_manager.fontManager.ttflist:
            name = getattr(entry, "name", None)
            if isinstance(name, str) and name.strip():
                installed.setdefault(name.strip().lower(), name.strip())
    except Exception:
        installed = {}

    selected: str | None = None
    for candidate in _KOREAN_FONT_CANDIDATES:
        matched = installed.get(candidate.lower())
        if matched:
            selected = matched
            break

    if selected:
        try:
            matplotlib.rcParams["font.family"] = selected
        except Exception:
            pass
        if not quiet:
            print(f"✅ 한글 Matplotlib 폰트 설정 완료: {selected} (axes.unicode_minus=False)")
        return selected

    current_family = matplotlib.rcParams.get("font.family", fallback_font)
    if isinstance(current_family, (list, tuple)):
        fallback_font = str(current_family[0]) if current_family else fallback_font
    elif isinstance(current_family, str) and current_family.strip():
        fallback_font = current_family.strip()

    if not quiet:
        print(
            f"⚠️ 설치된 한글 폰트를 찾지 못해 기본 폰트({fallback_font})로 폴백합니다. "
            "(Linux/Docker는 fonts-nanum 또는 fonts-noto-cjk 설치 권장)"
        )
    return fallback_font
