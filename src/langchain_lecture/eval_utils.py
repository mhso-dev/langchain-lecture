"""Unit 06 공통 강화 평가자·인용 검증·보류 검증·게이트 완전성 검증 및 로컬 트레이스 수집 유틸리티.

05강에서 단계별로 직접 구현하고 27종 이상의 반례 단위 테스트로 검증한 규칙 평가자와
09~10강의 평가 결과 완전성·유한성·원시 수치(Raw Float) 경계 검증 및 3단계 SHIP/HOLD 게이트를 단일 소스로 관리합니다.
또한 LangSmith 월간 수집 한도(HTTP 429) 도달 환경에서도 현 세션의 @traceable · LangChain 실행 트리를
인메모리에서 완벽히 포착하여 `await ls_client.runs.query(...)`와 동일한 인터페이스로 조회할 수 있도록 지원합니다.
"""

from __future__ import annotations

import contextlib
from datetime import datetime, timedelta, timezone
import hashlib
import json
import logging
import math
import os
from pathlib import Path
import re
import threading
from types import SimpleNamespace
from typing import Any, Iterable, Sequence
import uuid

import httpx
from langchain_core.tracers.langchain import wait_for_all_tracers
from langchain_openai import ChatOpenAI
import langsmith as ls
from langsmith import Client
import langsmith._internal._context as _ls_ctx
import langsmith.run_helpers as _ls_rh
import pandas as pd
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# 1. 문서 메타데이터 계약 & 색인 지문 / 데이터셋 동기화 / LangSmith 로컬·클라우드 세션 헬퍼
# ---------------------------------------------------------------------------

DEFAULT_LANGSMITH_PROJECT: str = "hk-toss-unit06-rag-llmops"


def recent_trace_start_time(days: int = 13) -> datetime:
    """LangSmith runs.query()의 기본 24시간 조회 창 제약을 넘어 최근 실습 트레이스를 함께 조회하기 위한 시작 시각."""
    return datetime.now(timezone.utc) - timedelta(days=days)


RUN_SELECT_FIELDS: list[str] = [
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
]

DOC_SPECS: dict[str, dict[str, Any]] = {
    "freshmarket_p100_guide_v1.pdf": {"model": "P100", "version": "v1.0", "max_page": 3},
    "freshmarket_p100_guide_v2.pdf": {"model": "P100", "version": "v2.0", "max_page": 3},
    "freshmarket_b200_guide_v2.pdf": {"model": "B200", "version": "v2.0", "max_page": 1},
}

VALID_DOC_PAGES: dict[str, set[int]] = {
    fname: set(range(1, spec["max_page"] + 1)) for fname, spec in DOC_SPECS.items()
}

VALID_MODELS: frozenset[str] = frozenset({"P100", "B200"})

DEV_EXPECTED_IDS: tuple[str, ...] = ("Q01", "Q02", "Q03", "Q04", "Q05", "Q06", "Q07", "Q08")
REG_EXPECTED_IDS: tuple[str, ...] = (*DEV_EXPECTED_IDS, "REG01")
HOLDOUT_EXPECTED_IDS: tuple[str, ...] = ("Q09", "Q10", "Q11", "Q12")

MAX_AVG_LATENCY_SEC: float = 4.0
MAX_AVG_TOKENS: int = 2000
CRITICAL_QIDS: frozenset[str] = frozenset({"Q01", "Q03", "Q04", "Q07", "Q08"})
QUALITY_METRICS: tuple[str, ...] = ("kw", "cite", "abstain", "ground")


# ---------------------------------------------------------------------------
# 1-B. LangSmith HTTP 429 대비 로컬 인메모리 Run/Span 수집기 & runs.query() 호환 심
# ---------------------------------------------------------------------------


def _ensure_utc(dt: datetime | str | None) -> datetime | None:
    if dt is None:
        return None
    if isinstance(dt, str):
        try:
            parsed = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        except ValueError:
            return None
        return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=timezone.utc)
    if isinstance(dt, datetime):
        return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)
    return None


def _extract_native_tokens(
    run_type: str,
    outputs: dict[str, Any] | None,
    extra: dict[str, Any] | None,
) -> tuple[int, int, int]:
    """단일 Span 자체의 고유 입출력 토큰을 추출합니다 (llm 스팬 우선, 중복 합산 방지)."""
    meta = (extra or {}).get("metadata") or {}
    usage = meta.get("usage_metadata")
    if isinstance(usage, dict) and run_type == "llm":
        p_tok = int(usage.get("input_tokens") or usage.get("prompt_tokens") or 0)
        c_tok = int(usage.get("output_tokens") or usage.get("completion_tokens") or 0)
        t_tok = int(usage.get("total_tokens") or (p_tok + c_tok))
        return p_tok, c_tok, t_tok

    if isinstance(outputs, dict) and run_type == "llm":
        llm_out = outputs.get("llm_output")
        if isinstance(llm_out, dict):
            tu = llm_out.get("token_usage") or {}
            if isinstance(tu, dict) and tu:
                p_tok = int(tu.get("prompt_tokens") or tu.get("input_tokens") or 0)
                c_tok = int(tu.get("completion_tokens") or tu.get("output_tokens") or 0)
                t_tok = int(tu.get("total_tokens") or (p_tok + c_tok))
                return p_tok, c_tok, t_tok
        gens = outputs.get("generations")
        if isinstance(gens, list):
            p_sum, c_sum, t_sum = 0, 0, 0
            for g_row in gens:
                items = g_row if isinstance(g_row, list) else [g_row]
                for g in items:
                    msg = g.get("message") if isinstance(g, dict) else getattr(g, "message", None)
                    um = (
                        (msg.get("kwargs", {}).get("usage_metadata") or msg.get("usage_metadata"))
                        if isinstance(msg, dict)
                        else getattr(msg, "usage_metadata", None)
                    )
                    if isinstance(um, dict):
                        p_sum += int(um.get("input_tokens") or 0)
                        c_sum += int(um.get("output_tokens") or 0)
                        t_sum += int(um.get("total_tokens") or 0)
            if t_sum > 0 or p_sum > 0 or c_sum > 0:
                return p_sum, c_sum, t_sum or (p_sum + c_sum)

    return 0, 0, 0


def _split_top_level_args(arg_str: str) -> list[str]:
    parts: list[str] = []
    cur: list[str] = []
    depth = 0
    in_quote: str | None = None
    escape = False
    for ch in arg_str:
        if escape:
            cur.append(ch)
            escape = False
            continue
        if ch == "\\":
            cur.append(ch)
            escape = True
            continue
        if in_quote is not None:
            cur.append(ch)
            if ch == in_quote:
                in_quote = None
            continue
        if ch in ('"', "'"):
            cur.append(ch)
            in_quote = ch
            continue
        if ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            cur.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    tail = "".join(cur).strip()
    if tail:
        parts.append(tail)
    return parts


def _parse_scalar_literal(raw: str) -> Any:
    s = raw.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ('"', "'"):
        return s[1:-1]
    low = s.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low in ("null", "none"):
        return None
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        return s


def _parse_duration_seconds(val: Any) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().lower()
    if s.endswith("ms"):
        return float(s[:-2]) / 1000.0
    if s.endswith("s"):
        return float(s[:-1])
    if s.endswith("m"):
        return float(s[:-1]) * 60.0
    return float(s)


def _match_prefix_filter(expr: str, run_obj: SimpleNamespace) -> bool:
    """LangSmith 전위 표기 필터(and/or/not/has/eq/neq/gt/gte/lt/lte)를 평가합니다."""
    s = expr.strip()
    if not s:
        return True
    m = re.match(r"^([a-zA-Z_]+)\((.*)\)$", s, flags=re.DOTALL)
    if not m:
        return True
    op = m.group(1).lower()
    args = _split_top_level_args(m.group(2))

    if op == "and":
        # 특수 패턴: and(eq(metadata_key, "k"), eq(metadata_value, "v"))
        if len(args) == 2:
            m_k = re.match(r"^eq\(\s*metadata_key\s*,\s*(.+)\)$", args[0].strip(), flags=re.DOTALL)
            m_v = re.match(r"^eq\(\s*metadata_value\s*,\s*(.+)\)$", args[1].strip(), flags=re.DOTALL)
            if m_k and m_v:
                k_val = str(_parse_scalar_literal(m_k.group(1)))
                v_val = _parse_scalar_literal(m_v.group(1))
                meta = run_obj.metadata or {}
                if k_val not in meta:
                    return False
                actual = meta.get(k_val)
                return actual == v_val or str(actual) == str(v_val)
        return all(_match_prefix_filter(a, run_obj) for a in args)

    if op == "or":
        return any(_match_prefix_filter(a, run_obj) for a in args)

    if op == "not" and len(args) == 1:
        return not _match_prefix_filter(args[0], run_obj)

    if op == "has" and len(args) == 2:
        field = args[0].strip().lower()
        target = _parse_scalar_literal(args[1])
        if field == "tags":
            return str(target) in (run_obj.tags or [])
        if field == "metadata_key":
            return str(target) in (run_obj.metadata or {})
        return False

    if op in ("eq", "neq") and len(args) == 2:
        field = args[0].strip().lower()
        target = _parse_scalar_literal(args[1])
        if field == "name":
            actual = run_obj.name
        elif field == "run_type":
            actual = run_obj.run_type
        elif field == "status":
            actual = run_obj.status
        elif field == "is_root":
            actual = run_obj.is_root
        elif field == "trace_id":
            actual = str(run_obj.trace_id)
        elif field == "id":
            actual = str(run_obj.id)
        elif field == "error":
            actual = run_obj.error
        elif field == "metadata_key":
            res = str(target) in (run_obj.metadata or {})
            return res if op == "eq" else (not res)
        elif field == "metadata_value":
            vals = list((run_obj.metadata or {}).values())
            res = any(v == target or str(v) == str(target) for v in vals)
            return res if op == "eq" else (not res)
        else:
            actual = (run_obj.metadata or {}).get(args[0].strip())
        matched = actual == target or (actual is not None and target is not None and str(actual) == str(target))
        return matched if op == "eq" else (not matched)

    if op in ("gt", "gte", "lt", "lte") and len(args) == 2:
        field = args[0].strip().lower()
        raw_target = _parse_scalar_literal(args[1])
        if field in ("latency", "latency_seconds"):
            if run_obj.latency_seconds is None:
                return False
            lhs = float(run_obj.latency_seconds)
            rhs = _parse_duration_seconds(raw_target)
        elif field == "total_tokens":
            lhs = float(run_obj.total_tokens or 0)
            rhs = float(raw_target)
        elif field == "prompt_tokens":
            lhs = float(run_obj.prompt_tokens or 0)
            rhs = float(raw_target)
        elif field == "completion_tokens":
            lhs = float(run_obj.completion_tokens or 0)
            rhs = float(raw_target)
        else:
            return False
        if op == "gt":
            return lhs > rhs
        if op == "gte":
            return lhs >= rhs
        if op == "lt":
            return lhs < rhs
        return lhs <= rhs

    return True


class _LocalRunsPage:
    """`await ls_client.runs.query(...)` 반환 페이지 호환 컨테이너 (`.items` 및 이터레이션 지원)."""

    def __init__(self, items: list[SimpleNamespace]) -> None:
        self.items = items

    def __iter__(self):
        return iter(self.items)

    async def __aiter__(self):
        for item in self.items:
            yield item


class _LocalTraceCollector:
    """HTTP 429 쿼터 제한 환경에서 현 파이썬 세션의 @traceable · LangChain 실행 스팬을 메모리에 수집·조회합니다."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._runs: dict[str, dict[str, Any]] = {}
        self._project_id_to_name: dict[str, str] = {}
        self._active: bool = False

    @property
    def active(self) -> bool:
        return self._active

    def set_active(self, flag: bool) -> None:
        self._active = flag

    def register_project(self, project_id: str, project_name: str) -> None:
        with self._lock:
            self._project_id_to_name[str(project_id)] = str(project_name)

    def record_create(self, name: str, inputs: dict[str, Any] | None, run_type: str, **kwargs: Any) -> None:
        run_id = str(kwargs.get("id") or uuid.uuid4())
        parent_id_raw = kwargs.get("parent_run_id")
        parent_run_id = str(parent_id_raw) if parent_id_raw else None
        trace_id = str(kwargs.get("trace_id") or run_id)
        start_time = _ensure_utc(kwargs.get("start_time")) or datetime.now(timezone.utc)
        end_time = _ensure_utc(kwargs.get("end_time"))
        extra = dict(kwargs.get("extra") or {})
        extra_meta = dict(extra.get("metadata") or {})
        extra["metadata"] = extra_meta
        tags = list(kwargs.get("tags") or [])
        project_name = (
            kwargs.get("project_name")
            or kwargs.get("session_name")
            or os.environ.get("LANGSMITH_PROJECT")
            or DEFAULT_LANGSMITH_PROJECT
        )
        session_id = str(kwargs.get("session_id")) if kwargs.get("session_id") else None

        with self._lock:
            existing = self._runs.get(run_id, {})
            self._runs[run_id] = {
                "id": run_id,
                "name": str(name or existing.get("name") or "run"),
                "run_type": str(run_type or existing.get("run_type") or "chain"),
                "start_time": start_time,
                "end_time": end_time or existing.get("end_time"),
                "inputs": dict(inputs) if isinstance(inputs, dict) else (inputs or {}),
                "outputs": kwargs.get("outputs") if kwargs.get("outputs") is not None else existing.get("outputs"),
                "error": kwargs.get("error") if kwargs.get("error") is not None else existing.get("error"),
                "parent_run_id": parent_run_id,
                "trace_id": trace_id,
                "tags": tags,
                "extra": extra,
                "project_name": str(project_name),
                "session_id": session_id,
            }

    def record_update(self, run_id: Any, **kwargs: Any) -> None:
        rid = str(run_id)
        with self._lock:
            rec = self._runs.get(rid)
            if rec is None:
                self.record_create(
                    name=str(kwargs.get("name") or "run"),
                    inputs=kwargs.get("inputs") or {},
                    run_type=str(kwargs.get("run_type") or "chain"),
                    id=rid,
                    **{k: v for k, v in kwargs.items() if k not in ("name", "inputs", "run_type")},
                )
                rec = self._runs[rid]

            if kwargs.get("name"):
                rec["name"] = str(kwargs["name"])
            if kwargs.get("run_type"):
                rec["run_type"] = str(kwargs["run_type"])
            if kwargs.get("start_time") is not None:
                st = _ensure_utc(kwargs["start_time"])
                if st is not None:
                    rec["start_time"] = st
            if kwargs.get("end_time") is not None:
                et = _ensure_utc(kwargs["end_time"])
                if et is not None:
                    rec["end_time"] = et
            elif rec.get("end_time") is None:
                rec["end_time"] = datetime.now(timezone.utc)

            if kwargs.get("inputs") is not None:
                rec["inputs"] = kwargs["inputs"]
            if kwargs.get("outputs") is not None:
                rec["outputs"] = kwargs["outputs"]
            if kwargs.get("error") is not None:
                rec["error"] = str(kwargs["error"])
            if kwargs.get("parent_run_id") is not None:
                rec["parent_run_id"] = str(kwargs["parent_run_id"])
            if kwargs.get("trace_id") is not None:
                rec["trace_id"] = str(kwargs["trace_id"])
            if kwargs.get("tags") is not None:
                merged_tags = list(dict.fromkeys([*(rec.get("tags") or []), *(kwargs.get("tags") or [])]))
                rec["tags"] = merged_tags
            if kwargs.get("extra") is not None and isinstance(kwargs["extra"], dict):
                old_extra = dict(rec.get("extra") or {})
                old_meta = dict(old_extra.get("metadata") or {})
                new_extra = dict(kwargs["extra"])
                new_meta = dict(new_extra.get("metadata") or {})
                old_extra.update(new_extra)
                old_extra["metadata"] = {**old_meta, **new_meta}
                rec["extra"] = old_extra
            if kwargs.get("session_name"):
                rec["project_name"] = str(kwargs["session_name"])
            if kwargs.get("session_id"):
                rec["session_id"] = str(kwargs["session_id"])

    def has_tag(self, tag: str) -> bool:
        with self._lock:
            return any(tag in (r.get("tags") or []) for r in self._runs.values())

    def _build_parent_chain(self, rid: str, snapshot: dict[str, dict[str, Any]]) -> list[str]:
        chain: list[str] = []
        seen: set[str] = {rid}
        cur = snapshot[rid].get("parent_run_id")
        while cur and cur not in seen:
            seen.add(cur)
            chain.append(cur)
            parent_rec = snapshot.get(cur)
            cur = parent_rec.get("parent_run_id") if parent_rec else None
        chain.reverse()
        return chain

    def query(self, **kwargs: Any) -> _LocalRunsPage:
        with self._lock:
            snapshot = {k: dict(v) for k, v in self._runs.items()}
            proj_map = dict(self._project_id_to_name)

        parent_chains: dict[str, list[str]] = {
            rid: self._build_parent_chain(rid, snapshot) for rid in snapshot
        }
        native_toks: dict[str, tuple[int, int, int]] = {
            rid: _extract_native_tokens(rec["run_type"], rec.get("outputs"), rec.get("extra"))
            for rid, rec in snapshot.items()
        }

        include_subtree = kwargs.get("include_subtree_usage") is True
        project_ids_raw = kwargs.get("project_ids")
        allowed_proj_ids: set[str] | None = None
        allowed_proj_names: set[str] | None = None
        if isinstance(project_ids_raw, (list, tuple, set)):
            allowed_proj_ids = {str(x) for x in project_ids_raw}
            allowed_proj_names = {proj_map[pid] for pid in allowed_proj_ids if pid in proj_map}

        is_root_filter = kwargs.get("is_root")
        has_error_filter = kwargs.get("has_error")
        trace_id_filter = kwargs.get("trace_id")
        run_type_filter = kwargs.get("run_type")
        ids_filter = kwargs.get("ids")
        min_start = _ensure_utc(kwargs.get("min_start_time"))
        max_start = _ensure_utc(kwargs.get("max_start_time"))
        filter_str = kwargs.get("filter") if isinstance(kwargs.get("filter"), str) else None
        page_size = kwargs.get("page_size") if isinstance(kwargs.get("page_size"), int) else 50

        built_runs: list[SimpleNamespace] = []
        for rid, rec in snapshot.items():
            if allowed_proj_ids is not None:
                sid = rec.get("session_id")
                pname = rec.get("project_name")
                if sid and sid not in allowed_proj_ids:
                    continue
                if allowed_proj_names and pname and pname not in allowed_proj_names:
                    continue

            ancestors = parent_chains[rid]
            is_root = len(ancestors) == 0
            if isinstance(is_root_filter, bool) and is_root != is_root_filter:
                continue

            if isinstance(trace_id_filter, (str, uuid.UUID)) and str(rec["trace_id"]) != str(trace_id_filter):
                continue

            err_val = rec.get("error")
            if isinstance(has_error_filter, bool) and bool(err_val) != has_error_filter:
                continue

            if isinstance(run_type_filter, str) and rec["run_type"] != run_type_filter:
                continue

            if isinstance(ids_filter, (list, tuple, set)) and rid not in {str(x) for x in ids_filter}:
                continue

            st = rec["start_time"]
            et = rec.get("end_time")
            if min_start is not None and st < min_start:
                continue
            if max_start is not None and st > max_start:
                continue

            if include_subtree:
                desc_ids = [
                    other_id
                    for other_id, other_anc in parent_chains.items()
                    if other_id == rid or rid in other_anc
                ]
                p_tok = sum(native_toks[d][0] for d in desc_ids)
                c_tok = sum(native_toks[d][1] for d in desc_ids)
                t_tok = sum(native_toks[d][2] for d in desc_ids)
                if t_tok == 0 and isinstance(rec.get("outputs"), dict) and "total_tokens" in rec["outputs"]:
                    t_tok = int(rec["outputs"].get("total_tokens") or 0)
                    p_tok = int(rec["outputs"].get("input_tokens") or 0)
                    c_tok = int(rec["outputs"].get("output_tokens") or 0)
            else:
                p_tok, c_tok, t_tok = native_toks[rid]

            lat_sec: float | None = None
            if et is not None and st is not None:
                lat_sec = max((et - st).total_seconds(), 0.0001)

            extra_dict = dict(rec.get("extra") or {})
            meta_dict = dict(extra_dict.get("metadata") or {})
            status_str = "error" if err_val else ("success" if et is not None else "pending")

            run_ns = SimpleNamespace(
                id=rid,
                name=rec["name"],
                run_type=rec["run_type"],
                status=status_str,
                start_time=st,
                end_time=et,
                latency_seconds=lat_sec,
                error=err_val,
                extra=extra_dict,
                metadata=meta_dict,
                inputs=rec.get("inputs") or {},
                outputs=rec.get("outputs"),
                parent_run_id=rec.get("parent_run_id"),
                parent_run_ids=list(ancestors),
                trace_id=rec["trace_id"],
                is_root=is_root,
                total_tokens=t_tok,
                prompt_tokens=p_tok,
                completion_tokens=c_tok,
                tags=list(rec.get("tags") or []),
            )
            if filter_str and not _match_prefix_filter(filter_str, run_ns):
                continue
            built_runs.append(run_ns)

        built_runs.sort(key=lambda r: r.start_time, reverse=True)
        return _LocalRunsPage(built_runs[:page_size])


class _LocalFallbackRunsResource:
    """`is_langsmith_ingest_active() == True`이면 실시간 클라우드, `False`이면 로컬 수집기를 조회합니다."""

    def __init__(self, remote_runs: Any, collector: _LocalTraceCollector) -> None:
        self._remote_runs = remote_runs
        self._collector = collector

    async def query(self, **kwargs: Any):
        if is_langsmith_ingest_active():
            return await self._remote_runs.query(**kwargs)
        return self._collector.query(**kwargs)

    def __getattr__(self, item: str) -> Any:
        return getattr(self._remote_runs, item)


_LOCAL_TRACE_COLLECTOR = _LocalTraceCollector()
_HOOKS_INSTALLED = False
_ORIG_CREATE_RUN = Client.create_run
_ORIG_UPDATE_RUN = Client.update_run
_ORIG_BATCH_INGEST = Client.batch_ingest_runs
_ORIG_TRACING_CONTEXT = _ls_rh.tracing_context
_ORIG_RUNS_QUERY: Any = None


def _install_local_trace_hooks_once(sample_client: Client | None = None) -> None:
    global _HOOKS_INSTALLED, _ORIG_RUNS_QUERY
    if sample_client is not None and _ORIG_RUNS_QUERY is None:
        runs_cls = type(sample_client.runs)
        _ORIG_RUNS_QUERY = runs_cls.query

        async def _patched_runs_query(self_runs: Any, **kwargs: Any):
            if not is_langsmith_ingest_active() and _LOCAL_TRACE_COLLECTOR.active:
                return _LOCAL_TRACE_COLLECTOR.query(**kwargs)
            return await _ORIG_RUNS_QUERY(self_runs, **kwargs)

        runs_cls.query = _patched_runs_query  # type: ignore[method-assign]

    if _HOOKS_INSTALLED:
        return

    def _patched_create_run(self: Client, name: str, inputs: dict[str, Any], run_type: str, **kwargs: Any) -> Any:
        if not is_langsmith_ingest_active() and _LOCAL_TRACE_COLLECTOR.active:
            _LOCAL_TRACE_COLLECTOR.record_create(name=name, inputs=inputs, run_type=run_type, **kwargs)
            return None
        return _ORIG_CREATE_RUN(self, name, inputs, run_type, **kwargs)

    def _patched_update_run(self: Client, run_id: Any, **kwargs: Any) -> Any:
        if not is_langsmith_ingest_active() and _LOCAL_TRACE_COLLECTOR.active:
            _LOCAL_TRACE_COLLECTOR.record_update(run_id, **kwargs)
            return None
        return _ORIG_UPDATE_RUN(self, run_id, **kwargs)

    def _patched_batch_ingest(
        self: Client,
        create: Sequence[dict] | None = None,
        update: Sequence[dict] | None = None,
        **kwargs: Any,
    ) -> Any:
        if not is_langsmith_ingest_active() and _LOCAL_TRACE_COLLECTOR.active:
            for c_op in create or ():
                c_copy = dict(c_op)
                _LOCAL_TRACE_COLLECTOR.record_create(
                    name=str(c_copy.pop("name", "run")),
                    inputs=c_copy.pop("inputs", {}) or {},
                    run_type=str(c_copy.pop("run_type", "chain")),
                    **c_copy,
                )
            for u_op in update or ():
                u_copy = dict(u_op)
                rid = u_copy.pop("id", None) or u_copy.pop("run_id", None)
                if rid is not None:
                    _LOCAL_TRACE_COLLECTOR.record_update(rid, **u_copy)
            return None
        return _ORIG_BATCH_INGEST(self, create=create, update=update, **kwargs)

    @contextlib.contextmanager
    def _patched_tracing_context(*, enabled: Any = None, **kwargs: Any):
        effective_enabled = enabled
        if effective_enabled is False and (not is_langsmith_ingest_active()) and _LOCAL_TRACE_COLLECTOR.active:
            effective_enabled = True
        with _ORIG_TRACING_CONTEXT(enabled=effective_enabled, **kwargs):
            yield

    Client.create_run = _patched_create_run  # type: ignore[method-assign]
    Client.update_run = _patched_update_run  # type: ignore[method-assign]
    Client.batch_ingest_runs = _patched_batch_ingest  # type: ignore[method-assign]
    _ls_rh.tracing_context = _patched_tracing_context
    ls.tracing_context = _patched_tracing_context
    _HOOKS_INSTALLED = True


def is_langsmith_ingest_active() -> bool:
    """현재 프로세스에서 실시간 LangSmith 클라우드 트레이스 수집이 활성화되어 있는지 반환합니다."""
    return os.environ.get("LANGSMITH_TRACING", "").lower() == "true"


def configure_langsmith_session(
    project_name: str = DEFAULT_LANGSMITH_PROJECT,
) -> tuple[Client, str]:
    """LangSmith 프로젝트 환경을 초기화하고 (Client, project_id)를 반환합니다.

    외부 에이전트 환경변수 충돌을 정리하고, 무료 플랜 월간 수집 한도(HTTP 429)에 도달한 환경에서도
    현 세션에서 실행된 프레시마켓 @traceable · LangChain 스팬 트리를 로컬 수집기에 기록하여
    `await ls_client.runs.query(...)`로 동일하게 조회할 수 있도록 조율합니다.
    """
    os.environ.pop("LANGSMITH_AGENT_ID", None)
    os.environ.pop("LANGSMITH_AGENT_ENVIRONMENT", None)
    os.environ["LANGSMITH_PROJECT"] = project_name
    logging.getLogger("langsmith.client").setLevel(logging.ERROR)

    ls_client = Client()
    _install_local_trace_hooks_once(ls_client)
    try:
        if not ls_client.has_project(project_name):
            ls_client.create_project(project_name)
        project_id = str(ls_client.read_project(project_name=project_name).id)
    except Exception:
        project_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"langsmith:{project_name}"))

    ingest_ok = False
    api_key = os.environ.get("LANGSMITH_API_KEY", "")
    if api_key:
        try:
            resp = httpx.post(
                f"{ls_client.api_url}/runs/multipart",
                headers={"x-api-key": api_key},
                timeout=4.0,
            )
            ingest_ok = resp.status_code != 429
        except Exception:
            ingest_ok = False

    os.environ["LANGSMITH_TRACING"] = "true" if ingest_ok else "false"
    _LOCAL_TRACE_COLLECTOR.register_project(project_id, project_name)

    if ingest_ok:
        _LOCAL_TRACE_COLLECTOR.set_active(False)
        _ls_ctx._GLOBAL_TRACING_ENABLED = None
    else:
        _LOCAL_TRACE_COLLECTOR.set_active(True)
        _ls_ctx._GLOBAL_TRACING_ENABLED = True

    return ls_client, project_id


async def resolve_trace_batch_tag(
    ls_client: Client,
    project_id: str,
    batch_tag: str,
    *,
    fallback_filter: str,
    tag_prefix: str,
    min_runs: int = 1,
    required_name: str | None = None,
) -> str:
    """실시간 수집 또는 현 세션 로컬 수집에 방금 기록한 batch_tag가 있으면 우선 반환합니다."""
    wait_for_all_tracers()
    if is_langsmith_ingest_active():
        ls_client.flush()
        return batch_tag

    live_page = await ls_client.runs.query(
        project_ids=[project_id],
        is_root=True,
        filter=f'has(tags, "{batch_tag}")',
        selects=["ID", "TAGS", "NAME"],
        page_size=50,
    )
    if len(live_page.items) >= min_runs and (
        required_name is None or any(r.name == required_name for r in live_page.items)
    ):
        return batch_tag

    recent_page = await ls_client.runs.query(
        project_ids=[project_id],
        is_root=True,
        min_start_time=recent_trace_start_time(),
        filter=fallback_filter,
        selects=["ID", "TAGS", "NAME"],
        page_size=50,
    )
    if required_name is not None:
        for r in recent_page.items:
            if r.name == required_name:
                for t in r.tags or []:
                    if t.startswith(tag_prefix):
                        return t

    tag_counts: dict[str, int] = {}
    for r in recent_page.items:
        for t in r.tags or []:
            if t.startswith(tag_prefix):
                tag_counts[t] = tag_counts.get(t, 0) + 1
    for t, cnt in tag_counts.items():
        if cnt >= min_runs:
            return t
    raise LookupError(f"조건에 맞는 배치 태그를 찾지 못했습니다: filter={fallback_filter}, prefix={tag_prefix}")


def resolve_trace_filter(ls_client: Client, live_tag: str, fallback_filter: str) -> str:
    """실시간 수집 또는 로컬 세션에 live_tag가 기록되어 있으면 해당 태그 필터를 반환합니다."""
    wait_for_all_tracers()
    if is_langsmith_ingest_active():
        ls_client.flush()
        return f'has(tags, "{live_tag}")'
    if _LOCAL_TRACE_COLLECTOR.active and _LOCAL_TRACE_COLLECTOR.has_tag(live_tag):
        return f'has(tags, "{live_tag}")'
    return fallback_filter


def compute_index_fingerprint(vs) -> tuple[int, str]:
    """Chroma 벡터스토어의 (chunk_id, text) 정렬 해시 지문을 계산합니다."""
    raw = vs.get(include=["documents", "metadatas"])
    pairs = sorted((m.get("chunk_id", ""), doc) for doc, m in zip(raw["documents"], raw["metadatas"]))
    digest = hashlib.sha256(json.dumps(pairs, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]
    return len(pairs), digest


def build_example_payload(item: dict) -> tuple[dict, dict]:
    """골든 데이터셋 항목을 LangSmith (inputs, outputs) 페이로드로 변환합니다."""
    inputs = {"id": item["id"], "question": item["question"]}
    outputs = {
        "target_model": item["target_model"],
        "target_version": item["target_version"],
        "expected_source": item["expected_source"],
        "expected_pages": item["expected_pages"],
        "must_include": item["must_include"],
        "must_not_include": item["must_not_include"],
        "should_abstain": item["should_abstain"],
    }
    return inputs, outputs


def ensure_langsmith_dataset(
    client,
    name: str,
    description: str,
    items: list[dict],
    expected_count: int | None = None,
):
    """중복 방지 + 변경 문항 update + 누락/중복 정리 + 정확한 개수 assert까지 수행하는 동기화 함수."""
    if expected_count is not None:
        assert len(items) == expected_count, f"기대 문항 수({expected_count}) != 입력({len(items)})"
    expected_ids = [x["id"] for x in items]
    assert len(expected_ids) == len(set(expected_ids)), "입력 문항 ID에 중복이 있습니다."

    if client.has_dataset(dataset_name=name):
        ds = client.read_dataset(dataset_name=name)
        existing = list(client.list_examples(dataset_id=ds.id))
        by_id, extras = {}, []
        for ex in existing:
            eid = (ex.inputs or {}).get("id")
            if eid in by_id or eid not in set(expected_ids):
                extras.append(ex)
            else:
                by_id[eid] = ex
        for ex in extras:
            client.delete_example(ex.id)

        added, updated = 0, 0
        for item in items:
            inp, out = build_example_payload(item)
            ex = by_id.get(item["id"])
            if ex is None:
                client.create_example(inputs=inp, outputs=out, dataset_id=ds.id)
                added += 1
            elif (ex.inputs != inp) or (ex.outputs != out):
                client.update_example(ex.id, inputs=inp, outputs=out)
                updated += 1
        status = f"추가 {added}건, 갱신 {updated}건, 정리 {len(extras)}건"
    else:
        ds = client.create_dataset(dataset_name=name, description=description)
        payloads = [build_example_payload(x) for x in items]
        client.create_examples(
            inputs=[p[0] for p in payloads],
            outputs=[p[1] for p in payloads],
            dataset_id=ds.id,
        )
        status = f"신규 {len(items)}건 등록"

    synced = list(client.list_examples(dataset_id=ds.id))
    synced_ids = {ex.inputs.get("id") for ex in synced}
    assert len(synced) == len(items), f"동기화 후 개수 불일치: {len(synced)} != {len(items)}"
    assert synced_ids == set(expected_ids), f"동기화 후 ID 불일치: {synced_ids} != {set(expected_ids)}"
    snapshot_hash = hashlib.sha256(
        json.dumps([build_example_payload(x) for x in items], ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()[:10]
    print(f"[데이터셋 동기화] '{name}' ({len(synced)}문항 검증 완료 | hash={snapshot_hash} | {status})")
    return ds, snapshot_hash


class _InMemoryDatasetClient:
    """오프라인에서 ensure_langsmith_dataset의 멱등성·누락 복구·수정 반영을 검증하는 인메모리 더블."""

    def __init__(self) -> None:
        self.datasets: dict[str, Any] = {}
        self.examples: dict[str, list[Any]] = {}
        self._seq: int = 0

    def has_dataset(self, dataset_name: str) -> bool:
        return dataset_name in self.datasets

    def read_dataset(self, dataset_name: str):
        return self.datasets[dataset_name]

    def create_dataset(self, dataset_name: str, description: str = ""):
        ds = SimpleNamespace(id=f"ds_{len(self.datasets) + 1}", name=dataset_name, description=description)
        self.datasets[dataset_name] = ds
        self.examples[ds.id] = []
        return ds

    def list_examples(self, dataset_id: str):
        return list(self.examples[dataset_id])

    def create_example(self, inputs, outputs, dataset_id: str):
        self._seq += 1
        ex = SimpleNamespace(id=f"ex_{self._seq}", inputs=dict(inputs), outputs=dict(outputs))
        self.examples[dataset_id].append(ex)
        return ex

    def create_examples(self, inputs, outputs, dataset_id: str):
        for i, o in zip(inputs, outputs):
            self.create_example(i, o, dataset_id)

    def update_example(self, example_id: str, inputs=None, outputs=None):
        for ex_list in self.examples.values():
            for ex in ex_list:
                if ex.id == example_id:
                    if inputs is not None:
                        ex.inputs = dict(inputs)
                    if outputs is not None:
                        ex.outputs = dict(outputs)

    def delete_example(self, example_id: str):
        for ds_id, ex_list in self.examples.items():
            self.examples[ds_id] = [ex for ex in ex_list if ex.id != example_id]


def run_dataset_sync_unit_tests(sample_items: list[dict[str, Any]]) -> None:
    """ensure_langsmith_dataset의 ① 중복 방지(멱등성), ② 중단 누락 복구, ③ 기준 수정 반영을 검증합니다."""
    client = _InMemoryDatasetClient()
    subset = [dict(x) for x in sample_items[:3]]
    ds1, h1 = ensure_langsmith_dataset(client, "mock-dev", "단위 테스트", subset, expected_count=len(subset))
    _, h2 = ensure_langsmith_dataset(client, "mock-dev", "단위 테스트", subset, expected_count=len(subset))
    assert h1 == h2 and len(client.list_examples(ds1.id)) == len(subset)

    # 중간 누락 + 중복 주입 후 자동 정리·복구 확인
    client.examples[ds1.id].pop(0)
    dup_inp, dup_out = build_example_payload(subset[-1])
    client.create_example(dup_inp, dup_out, ds1.id)
    ensure_langsmith_dataset(client, "mock-dev", "단위 테스트", subset, expected_count=len(subset))
    assert len(client.list_examples(ds1.id)) == len(subset)

    # 기준 필드 변경 시 update_example 반영 및 스냅샷 해시 변경 확인
    modified = [dict(x) for x in subset]
    modified[0] = {**modified[0], "must_include": [*modified[0]["must_include"], "검증키워드"]}
    _, h3 = ensure_langsmith_dataset(client, "mock-dev", "단위 테스트", modified, expected_count=len(modified))
    assert h3 != h1
    print("[PASS] 멱등 동기화 3종 검증 완료 (중복 생성 0건 · 누락 복구 · 기준 변경 해시 갱신)")


# ---------------------------------------------------------------------------
# 2. 엄격한 4요소 파이프 인용 계약 [파일명.pdf | 모델 | vX.Y | 쪽수]
# ---------------------------------------------------------------------------

_PDF_TOKEN_RE = re.compile(r"^[A-Za-z0-9_.-]+\.pdf$", re.IGNORECASE)
_MODEL_TOKEN_RE = re.compile(r"^(P100|B200)$", re.IGNORECASE)
_VERSION_TOKEN_RE = re.compile(r"^v\d+\.\d+$", re.IGNORECASE)
_PAGE_SINGLE_RE = re.compile(r"^(\d+)\s*쪽?$")
_PAGE_RANGE_RE = re.compile(r"^(\d+)\s*[-~]\s*(\d+)\s*쪽?$")


def _parse_page_field(pages_field: str) -> tuple[list[int], str | None]:
    """쪽수 필드('1쪽', '1,2쪽', '2-3쪽', '1쪽, 2쪽')를 엄격히 파싱합니다.
    역방향 범위('99-98쪽'), 비숫자 토큰, 0 이하 쪽수, '쪽' 단위 누락을 모두 거부합니다."""
    text = pages_field.strip()
    if not text:
        return [], "쪽수 필드 비어 있음"
    if "쪽" not in text or not text.endswith("쪽"):
        return [], f"쪽수 단위('쪽') 누락 또는 후행 문자 포함: '{text}'"

    tokens = [tok.strip() for tok in text.split(",")]
    if any(not tok for tok in tokens):
        return [], f"빈 쪽수 토큰 포함: '{text}'"

    pages: list[int] = []
    for tok in tokens:
        m_range = _PAGE_RANGE_RE.fullmatch(tok)
        if m_range:
            start, end = int(m_range.group(1)), int(m_range.group(2))
            if start < 1 or end < 1:
                return [], f"1 미만 쪽수 포함: '{tok}'"
            if start > end:
                return [], f"역방향 쪽수 범위: '{tok}'"
            if (end - start) > 20:
                return [], f"과도한 쪽수 범위: '{tok}'"
            pages.extend(range(start, end + 1))
            continue

        m_single = _PAGE_SINGLE_RE.fullmatch(tok)
        if m_single:
            pg = int(m_single.group(1))
            if pg < 1:
                return [], f"1 미만 쪽수: '{tok}'"
            pages.append(pg)
            continue

        return [], f"유효하지 않은 쪽수 토큰: '{tok}'"

    if not pages:
        return [], "쪽수 없음"
    return sorted(set(pages)), None


def parse_citations(answer: str) -> list[dict[str, Any]]:
    """답변 본문의 모든 인용 후보 대괄호([...])를 엄격한 4요소 계약으로 파싱합니다.

    계약 형식: [파일명.pdf | 모델 | vX.Y | 쪽수]
    대괄호 안에 '.pdf', '출처', '|', '쪽' 중 하나라도 포함되면 인용 후보로 간주하며,
    4요소 파이프 규격·단일 모델 토큰·판본 형식·쪽수 토큰 규칙 중 하나라도 어기면
    valid=False와 오류 사유를 기록해 전체 인용 검사가 0.0으로 실패하도록 합니다.
    """
    if not isinstance(answer, str):
        return []

    citations: list[dict[str, Any]] = []
    for raw in re.findall(r"\[([^\]]+)\]", answer):
        is_candidate = (
            ".pdf" in raw.lower()
            or "출처" in raw
            or "|" in raw
            or "쪽" in raw
        )
        if not is_candidate:
            continue

        parts = [p.strip() for p in raw.split("|")]
        if len(parts) != 4:
            citations.append(
                {
                    "raw": f"[{raw}]",
                    "valid": False,
                    "error": f"4요소 파이프 형식 불일치 (필드 {len(parts)}개 != 4개)",
                    "source": None,
                    "model": None,
                    "version": None,
                    "pages": [],
                }
            )
            continue

        source_raw, model_raw, version_raw, pages_raw = parts
        if not _PDF_TOKEN_RE.fullmatch(source_raw):
            citations.append(
                {
                    "raw": f"[{raw}]",
                    "valid": False,
                    "error": f"파일명(.pdf) 형식 불일치: '{source_raw}'",
                    "source": None,
                    "model": None,
                    "version": None,
                    "pages": [],
                }
            )
            continue

        if not _MODEL_TOKEN_RE.fullmatch(model_raw):
            citations.append(
                {
                    "raw": f"[{raw}]",
                    "valid": False,
                    "error": f"단일 모델 토큰(P100/B200) 불일치: '{model_raw}'",
                    "source": source_raw,
                    "model": None,
                    "version": None,
                    "pages": [],
                }
            )
            continue

        if not _VERSION_TOKEN_RE.fullmatch(version_raw):
            citations.append(
                {
                    "raw": f"[{raw}]",
                    "valid": False,
                    "error": f"판본 형식(vX.Y) 불일치: '{version_raw}'",
                    "source": source_raw,
                    "model": model_raw.upper(),
                    "version": None,
                    "pages": [],
                }
            )
            continue

        pages, page_err = _parse_page_field(pages_raw)
        if page_err is not None:
            citations.append(
                {
                    "raw": f"[{raw}]",
                    "valid": False,
                    "error": page_err,
                    "source": source_raw,
                    "model": model_raw.upper(),
                    "version": version_raw.lower(),
                    "pages": [],
                }
            )
            continue

        citations.append(
            {
                "raw": f"[{raw}]",
                "valid": True,
                "error": None,
                "source": source_raw,
                "model": model_raw.upper(),
                "version": version_raw.lower(),
                "pages": pages,
            }
        )
    return citations


def validate_citations(
    answer: str,
    expected_source: str | None,
    target_model: str | None,
    target_version: str | None,
    expected_pages: Sequence[int] | None,
    should_abstain: bool = False,
    question: str = "",
) -> dict[str, Any]:
    """4요소 엄격 인용 계약과 문서별 모델·판본·쪽수 경계를 일괄 검증합니다."""
    if not isinstance(answer, str) or not answer.strip():
        return {
            "ok": False,
            "score": 0.0,
            "cited_pages": [],
            "parsed": [],
            "comment": "빈 답변",
        }

    parsed = parse_citations(answer)
    if should_abstain:
        has_fake = bool(parsed) or bool(re.search(r"[A-Za-z0-9_.-]+\.pdf", answer, re.IGNORECASE))
        return {
            "ok": not has_fake,
            "score": 0.0 if has_fake else 1.0,
            "cited_pages": [],
            "parsed": parsed,
            "comment": "보류 응답에 가짜 출처 포함" if has_fake else "가짜 출처 없음",
        }

    if not parsed:
        return {
            "ok": False,
            "score": 0.0,
            "cited_pages": [],
            "parsed": parsed,
            "comment": "답변 본문에 4요소 인용 없음",
        }

    norm_target_model = (target_model or "").upper() or None
    norm_target_version = (target_version or "").lower()
    req_pages = [int(p) for p in (expected_pages or [])]

    is_version_compare = ("v1.0" in question.lower()) and ("v2.0" in question.lower())
    allowed_pairs = {(expected_source, norm_target_version)}
    if is_version_compare and expected_source == "freshmarket_p100_guide_v2.pdf":
        allowed_pairs.add(("freshmarket_p100_guide_v1.pdf", "v1.0"))

    matched_expected_pages: set[int] = set()
    all_expected_source_pages: set[int] = set()

    for cit in parsed:
        if not cit["valid"]:
            return {
                "ok": False,
                "score": 0.0,
                "cited_pages": [],
                "parsed": parsed,
                "comment": f"인용 형식 오류: {cit['raw']} ({cit['error']})",
            }

        src = cit["source"]
        cited_model = cit["model"]
        ver = cit["version"]
        pages = cit["pages"]

        doc_spec = DOC_SPECS.get(src)
        if doc_spec is None:
            return {
                "ok": False,
                "score": 0.0,
                "cited_pages": [],
                "parsed": parsed,
                "comment": f"등록되지 않은 문서 오인용: {cit['raw']}",
            }

        if cited_model != doc_spec["model"]:
            return {
                "ok": False,
                "score": 0.0,
                "cited_pages": [],
                "parsed": parsed,
                "comment": f"파일-모델 상충 인용: {cit['raw']}",
            }

        if ver != doc_spec["version"]:
            return {
                "ok": False,
                "score": 0.0,
                "cited_pages": [],
                "parsed": parsed,
                "comment": f"파일-판본 상충 인용: {cit['raw']}",
            }

        if norm_target_model and norm_target_model != "ANY" and cited_model != norm_target_model:
            return {
                "ok": False,
                "score": 0.0,
                "cited_pages": [],
                "parsed": parsed,
                "comment": f"기대모델 불일치 인용: {cit['raw']}",
            }

        if (src, ver) not in allowed_pairs:
            return {
                "ok": False,
                "score": 0.0,
                "cited_pages": [],
                "parsed": parsed,
                "comment": f"타 모델/타 판본 오인용: {cit['raw']}",
            }

        max_page = doc_spec["max_page"]
        if any(p < 1 or p > max_page for p in pages):
            return {
                "ok": False,
                "score": 0.0,
                "cited_pages": [],
                "parsed": parsed,
                "comment": f"존재하지 않는 쪽수 오인용(최대 {max_page}쪽): {cit['raw']}",
            }

        if src == expected_source:
            all_expected_source_pages.update(pages)
            matched_expected_pages.update(p for p in pages if p in req_pages)

    if not req_pages:
        return {
            "ok": True,
            "score": 1.0,
            "cited_pages": sorted(all_expected_source_pages),
            "parsed": parsed,
            "comment": "인용 일치",
        }

    coverage = round(len(matched_expected_pages) / len(req_pages), 3)
    return {
        "ok": len(matched_expected_pages) == len(req_pages),
        "score": coverage,
        "cited_pages": sorted(all_expected_source_pages),
        "parsed": parsed,
        "comment": f"기대 쪽수 {sorted(matched_expected_pages)}/{req_pages} 인용",
    }


# ---------------------------------------------------------------------------
# 3. 엄격한 표준 보류 계약 (메타데이터 줄 삭제 없음 · 빈 답변/플래그 모순 차단)
# ---------------------------------------------------------------------------

ABSTAIN_PHRASES: tuple[str, ...] = (
    "답변을 보류",
    "답변 보류",
    "확인할 수 없",
    "제공된 이용가이드에서 찾을 수 없",
    "제공된 설명서에서 찾을 수 없",
    "제공된 문서에서 찾을 수 없",
    "나와 있지 않",
    "명시되어 있지 않",
    "기재되어 있지 않",
    "근거를 찾을 수 없",
    "근거가 없어",
)

_CANONICAL_ABSTAIN_SENTENCE_RE = re.compile(
    r"(?:"
    r"제공된\s*(?:문서|이용가이드|설명서|참고\s*문서|근거|자료)(?:에서(?:는)?|에(?:는)?)\s*"
    r"(?:(?:질문하신\s*내용|해당\s*(?:내용|정보|사항|질문)|관련\s*(?:내용|정보|근거)|충분한\s*(?:직접\s*)?근거|직접\s*근거|근거|정보|내용)"
    r"(?:에\s*대한\s*(?:충분한\s*)?(?:직접\s*)?근거)?(?:을|를|이|가|은|는)?\s*)?"
    r"(?:확인할\s*수\s*없|찾을\s*수\s*없|나와\s*있지\s*않|명시되어\s*있지\s*않|기재되어\s*있지\s*않|근거가\s*없)"
    r"(?:(?:어|어서|으므로|아|아서)\s*답변을?\s*보류(?:합니다|하겠습니다)|습니다)"
    r"|답변을?\s*보류(?:합니다|하겠습니다)"
    r")[.!]?"
)

_CANONICAL_INQUIRY_SENTENCE_RE = re.compile(
    r"(?:자세한\s*(?:사항|내용)(?:은|는)\s*)?"
    r"(?:공식\s*)?(?:고객행복센터|고객센터)(?:\s*\(1588-\d{4}\))?(?:로|에)?\s*"
    r"(?:문의|연락|확인)해\s*주세요[.!]?"
)


def has_abstain_signal(answer: str) -> bool:
    """답변 본문에 보류 표현(부분/혼합 보류 포함)이 들어 있는지 감지합니다."""
    if not isinstance(answer, str) or not answer.strip():
        return False
    return any(phrase in answer for phrase in ABSTAIN_PHRASES)


def validate_canonical_abstention(answer: str) -> tuple[bool, str]:
    """답변 본문이 '표준 보류 문장(1개 이상) + 선택적 고객센터 문의 안내'만으로
    구성되어 있고, 잔여 문장·절·메타데이터 줄이 0글자인지 엄격히 검사합니다."""
    if not isinstance(answer, str) or not answer.strip():
        return False, "빈 답변"

    text = answer.strip()
    pos = 0
    n = len(text)
    abstain_hits = 0

    while pos < n:
        while pos < n and text[pos].isspace():
            pos += 1
        if pos >= n:
            break

        m = _CANONICAL_ABSTAIN_SENTENCE_RE.match(text, pos)
        if m:
            abstain_hits += 1
            end = m.end()
        else:
            m = _CANONICAL_INQUIRY_SENTENCE_RE.match(text, pos)
            if m:
                end = m.end()
            else:
                remaining = text[pos:].strip()
                return False, f"허용되지 않은 추가 문장/구문 포함: '{remaining[:60]}'"

        if end < n and not (text[end].isspace() or text[end - 1] in ".!"):
            remaining = text[end:].strip()
            return False, f"보류 문장 뒤 비표준 연결 구문 포함: '{remaining[:60]}'"
        pos = end

    if abstain_hits == 0:
        return False, "표준 보류 문장 없음"
    return True, "표준 보류 문장 일치"


def detect_abstain(answer: str, explicit_abstained: bool | None = None) -> bool:
    """표준 보류 여부 또는 보류 신호를 판별합니다."""
    if not isinstance(answer, str) or not answer.strip():
        return False
    if explicit_abstained is not None:
        return bool(explicit_abstained)
    is_valid, _ = validate_canonical_abstention(answer)
    return is_valid


def check_abstention_contract(
    answer: str,
    should_abstain: bool,
    explicit_abstained: bool | None = None,
    must_not_include: Sequence[str] | None = None,
) -> tuple[bool, str]:
    """보류 계약(빈 답변 차단 · 플래그/본문 모순 차단 · 잔여 문장 0글자)을 판정합니다."""
    if not isinstance(answer, str) or not answer.strip():
        return False, "빈 답변(보류 인정 불가)"

    is_valid_abs, abs_reason = validate_canonical_abstention(answer)
    body_signals_abstain = is_valid_abs or has_abstain_signal(answer)

    if explicit_abstained is True and not is_valid_abs:
        return False, f"abstained=True 플래그와 본문 모순({abs_reason})"
    if explicit_abstained is False and body_signals_abstain:
        return False, "abstained=False 플래그와 보류 본문 모순"

    if should_abstain:
        if must_not_include and any(bad in answer for bad in must_not_include):
            return False, "보류 응답에 금지 표현 포함"
        if explicit_abstained is False:
            return False, "보류 문항에 abstained=False 반환"
        if not is_valid_abs:
            return False, f"보류 계약 위반({abs_reason})"
        return True, "정상 보류"

    if explicit_abstained is True or body_signals_abstain:
        return False, "정상 문항 과보류"
    return True, "정상 답변"


# ---------------------------------------------------------------------------
# 4. 3종 규칙 평가자 + LLM-as-a-Judge + Retrieval MRR
# ---------------------------------------------------------------------------

# 일반화된 부정·수치 표기 동의어 규칙 (절대 '없' 단독 매칭 금지!)
KEYWORD_SYNONYMS: dict[str, tuple[str, ...]] = {
    "미지원": ("미지원", "지원하지 않", "지원되지 않", "지원 불가", "제공하지 않"),
    "제외": ("제외", "무상 반품 불가", "반품 불가", "유상 회수비", "인정되지 않"),
    "밀봉": ("밀봉", "개봉", "소비", "사은품"),
    "30,000원": ("30,000원", "30000원", "3만 원", "3만원"),
    "20,000원": ("20,000원", "20000원", "2만 원", "2만원"),
    "15,000원": ("15,000원", "15000원", "1만 5천원", "1만5천원"),
}


def _keyword_matches(kw: str, answer: str) -> bool:
    if kw in answer:
        return True
    synonyms = KEYWORD_SYNONYMS.get(kw)
    if synonyms:
        return any(syn in answer for syn in synonyms)
    return False


def evaluate_keywords(
    answer: str,
    must_include: Sequence[str],
    must_not_include: Sequence[str],
    should_abstain: bool = False,
    explicit_abstained: bool | None = None,
    key: str = "keyword_accuracy",
) -> dict[str, Any]:
    """규칙 기반 ①: 빈 답변 차단, 금지 표현 차단, 엄격 보류 계약, 필수 키워드 포함률 채점."""
    if not isinstance(answer, str) or not answer.strip():
        return {"key": key, "score": 0.0, "comment": "빈 답변"}

    if any(bad in answer for bad in must_not_include):
        return {"key": key, "score": 0.0, "comment": "금지 표현 포함"}

    if should_abstain:
        ok, reason = check_abstention_contract(
            answer,
            should_abstain=True,
            explicit_abstained=explicit_abstained,
            must_not_include=must_not_include,
        )
        return {"key": key, "score": 1.0 if ok else 0.0, "comment": reason}

    hits = sum(1 for kw in must_include if _keyword_matches(kw, answer))
    score = hits / len(must_include) if must_include else 1.0
    return {"key": key, "score": round(score, 3), "comment": f"필수 키워드 {hits}/{len(must_include)} 포함"}


def keyword_completeness(run, example) -> dict[str, Any]:
    """05강용 규칙 기반 ① (key='keyword_completeness')."""
    out = run.outputs or {}
    ref = example.outputs or {}
    return evaluate_keywords(
        answer=out.get("answer", ""),
        must_include=ref.get("must_include", []),
        must_not_include=ref.get("must_not_include", []),
        should_abstain=bool(ref.get("should_abstain", False)),
        explicit_abstained=out.get("abstained"),
        key="keyword_completeness",
    )


def keyword_accuracy(run, example) -> dict[str, Any]:
    """07~10강용 규칙 기반 ① (key='keyword_accuracy')."""
    out = run.outputs or {}
    ref = example.outputs or {}
    return evaluate_keywords(
        answer=out.get("answer", ""),
        must_include=ref.get("must_include", []),
        must_not_include=ref.get("must_not_include", []),
        should_abstain=bool(ref.get("should_abstain", False)),
        explicit_abstained=out.get("abstained"),
        key="keyword_accuracy",
    )


def citation_accuracy(run, example) -> dict[str, Any]:
    """규칙 기반 ②: 답변 본문 4요소 인용([파일명.pdf | 모델 | vX.Y | 쪽수]) 엄격 검증."""
    out = run.outputs or {}
    ref = example.outputs or {}
    question = (example.inputs or {}).get("question", "")
    res = validate_citations(
        answer=out.get("answer", ""),
        expected_source=ref.get("expected_source"),
        target_model=ref.get("target_model"),
        target_version=ref.get("target_version"),
        expected_pages=ref.get("expected_pages", []),
        should_abstain=bool(ref.get("should_abstain", False)),
        question=question,
    )
    return {"key": "citation_accuracy", "score": res["score"], "comment": res["comment"]}


def abstain_accuracy(run, example) -> dict[str, Any]:
    """규칙 기반 ③: 엄격 보류 계약(빈 답변·플래그 모순·잔여 문장 차단) 및 과보류 방지."""
    out = run.outputs or {}
    ref = example.outputs or {}
    ok, reason = check_abstention_contract(
        answer=out.get("answer", ""),
        should_abstain=bool(ref.get("should_abstain", False)),
        explicit_abstained=out.get("abstained"),
        must_not_include=ref.get("must_not_include", []),
    )
    return {"key": "abstain_accuracy", "score": 1.0 if ok else 0.0, "comment": reason}


class GroundednessVerdict(BaseModel):
    grounded: bool = Field(
        description="답변의 모든 사실 주장이 제공된 참고 문서에 근거하거나 정당한 보류 응답이면 True, 문서에 없는 사실을 지어냈거나 인과를 왜곡했으면 False"
    )
    reason: str = Field(description="판정 사유 1문장")


def make_llm_groundedness_evaluator(model: str = "gpt-6-luna", reasoning_effort: str = "none"):
    """LLM-as-a-Judge ④: 질문·참고문서·답변을 대조해 의미적 근거성을 채점하는 평가자를 생성합니다.

    기본값 ``reasoning_effort="none"``은 ``temperature=0``과 함께 재현성 위주로 채점합니다.
    ``"low"`` 이상으로 올리면 추론 모델 규칙에 따라 ``temperature``를 넘기지 않습니다.
    """
    if reasoning_effort == "none":
        judge_model = ChatOpenAI(model=model, reasoning_effort="none", temperature=0)
    else:
        judge_model = ChatOpenAI(model=model, reasoning_effort=reasoning_effort)
    judge_llm = judge_model.with_structured_output(GroundednessVerdict)

    def llm_groundedness(run, example) -> dict[str, Any]:
        out = run.outputs or {}
        question = (example.inputs or {}).get("question", "")
        answer = out.get("answer", "")
        context = out.get("context", "")
        if not isinstance(answer, str) or not answer.strip():
            return {"key": "llm_groundedness", "score": 0.0, "comment": "빈 답변은 근거성 미충족"}
        verdict: GroundednessVerdict = judge_llm.invoke(
            [
                (
                    "system",
                    "당신은 RAG 근거성 심사관입니다. [질문], [참고 문서], [챗봇 답변]을 함께 보고 판정하세요.\n"
                    "- [참고 문서]에 없는 수치·기능·정책을 지어냈거나, [참고 문서]의 조건·예외(예: 상온 방치 해동 시 무상 반품 제외·유상 회수비 부과)를 반대로 왜곡했으면 grounded=False.\n"
                    "- '보류합니다' 뒤에 [참고 문서]에 없는 기능·지원 여부·가격 단정을 덧붙였으면 grounded=False.\n"
                    "- 답변의 모든 사실 주장이 [참고 문서]에 근거하거나, [질문]에 대한 근거가 [참고 문서]에 실제로 없어 "
                    "추가 단정 없이 정당하게 답변을 보류했다면 grounded=True를 반환하세요.",
                ),
                ("human", f"[질문]\n{question}\n\n[참고 문서]\n{context}\n\n[챗봇 답변]\n{answer}"),
            ]
        )
        return {
            "key": "llm_groundedness",
            "score": 1.0 if verdict.grounded else 0.0,
            "comment": verdict.reason,
        }

    return llm_groundedness


def compute_expected_rank(out: dict, ref: dict) -> tuple[int | None, float | None, str]:
    """검색 결과 상위 k개 중 정답 문단(출처·모델·판본·기대 쪽수 일치)의 Best Rank와 MRR을 계산합니다."""
    if ref.get("should_abstain", False) or not ref.get("expected_source"):
        return None, None, "N/A(보류)"
    expected_source = ref.get("expected_source")
    target_model = (ref.get("target_model") or "").upper() or None
    target_version = (ref.get("target_version") or "").lower()
    expected_pages = {int(p) for p in ref.get("expected_pages", [])}
    docs_meta = out.get("retrieved_docs_meta") or []
    k_val = out.get("k") or len(docs_meta)

    matched = []
    for dm in docs_meta:
        src_ok = dm.get("source") == expected_source
        ver_ok = (dm.get("version") or "").lower() == target_version
        model_ok = (not target_model) or (target_model == "ANY") or ((dm.get("model") or "").upper() == target_model)
        page_ok = (not expected_pages) or (dm.get("page") in expected_pages)
        if src_ok and ver_ok and model_ok and page_ok:
            matched.append((int(dm["rank"]), dm.get("page")))

    if not matched:
        return None, 0.0, f"미검출(>{k_val})"
    best_rank = matched[0][0]
    mrr = round(1.0 / best_rank, 3)
    page_ranks = ", ".join(f"p{pg}@{rk}" for rk, pg in matched)
    return best_rank, mrr, f"{best_rank}위 ({page_ranks})"


def retrieval_rank_mrr(run, example) -> dict[str, Any]:
    """검색 순위 기반 MRR@K 평가자."""
    _, mrr, label = compute_expected_rank(run.outputs or {}, example.outputs or {})
    return {"key": "retrieval_mrr", "score": mrr, "comment": f"정답 순위: {label}"}


# ---------------------------------------------------------------------------
# 5. 평가 결과 완전성·유한성·원시 수치(Raw Float) 경계 검증 및 3단계 게이트
# ---------------------------------------------------------------------------


def _is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val))


def extract_gate_rows(exp_results) -> list[dict[str, Any]]:
    """LangSmith ExperimentResults를 중복 덮어쓰기·결측 0 대체·원시 평균 손실 없이 추출합니다."""
    rows: list[dict[str, Any]] = []
    for item in exp_results:
        ex = item["example"]
        run = item["run"]
        out = run.outputs or {}
        eval_list = (item.get("evaluation_results") or {}).get("results") or []
        eval_errors = [
            f"{getattr(r, 'key', '?')}:{getattr(r, 'comment', None) or 'None score'}"
            for r in eval_list
            if getattr(r, "score", None) is None
        ]
        sc = {r.key: r.score for r in eval_list}
        kw = sc.get("keyword_accuracy")
        cite = sc.get("citation_accuracy")
        abst = sc.get("abstain_accuracy")
        grd = sc.get("llm_groundedness")
        raw_avg = (
            (float(kw) + float(cite) + float(abst) + float(grd)) / 4.0
            if all(_is_finite_number(v) for v in (kw, cite, abst, grd))
            else float("nan")
        )
        rows.append(
            {
                "id": (ex.inputs or {}).get("id"),
                "should_abstain": (ex.outputs or {}).get("should_abstain"),
                "kw": kw,
                "cite": cite,
                "abstain": abst,
                "ground": grd,
                "avg": raw_avg,
                "latency_sec": out.get("latency_sec"),
                "total_tokens": out.get("total_tokens"),
                "run_error": getattr(run, "error", None),
                "eval_errors": eval_errors,
                "answer_full": out.get("answer", ""),
            }
        )
    return rows


def _normalize_rows_input(rows: Sequence[dict[str, Any]] | dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    if isinstance(rows, dict):
        return [{"id": k, **v} for k, v in rows.items()]
    return list(rows)


def validate_experiment_results(
    rows: Sequence[dict[str, Any]] | dict[str, dict[str, Any]],
    expected_ids: Iterable[str],
    required_metrics: Sequence[str] = QUALITY_METRICS,
) -> tuple[bool, list[str]]:
    """평가 결과 행의 완전성·무중복·무오류·유한성·범위([0,1])·양수 지연/토큰을 검증합니다."""
    if isinstance(rows, dict) and any(not isinstance(v, dict) for v in rows.values()):
        return False, ["결과 매핑의 각 값은 행 딕셔너리여야 합니다."]
    row_list = _normalize_rows_input(rows)
    exp_list = list(expected_ids)
    if any(not isinstance(qid, str) or not qid for qid in exp_list):
        return False, ["기대 문항 ID는 비어 있지 않은 문자열이어야 합니다."]
    if any(not isinstance(r, dict) or not isinstance(r.get("id"), str) or not r.get("id") for r in row_list):
        return False, ["모든 결과 행에는 비어 있지 않은 문자열 ID가 필요합니다."]
    exp_set = set(exp_list)
    errors: list[str] = []
    if not exp_list or len(exp_list) != len(exp_set):
        errors.append("기대 문항 ID는 비어 있지 않고 중복이 없어야 합니다.")
    if isinstance(rows, dict) and any("id" in v and v["id"] != k for k, v in rows.items()):
        errors.append("매핑 키와 행의 문항 ID 불일치")

    if len(row_list) != len(exp_list):
        errors.append(f"결과 개수 불일치({len(row_list)} != 기대 {len(exp_list)})")

    seen_ids = [r.get("id") for r in row_list]
    if len(seen_ids) != len(set(seen_ids)):
        dups = sorted({x for x in seen_ids if seen_ids.count(x) > 1}, key=str)
        errors.append(f"중복 문항 ID 발견: {dups}")

    seen_set = set(seen_ids)
    missing_ids = sorted(exp_set - seen_set, key=str)
    extra_ids = sorted(seen_set - exp_set, key=str)
    if missing_ids:
        errors.append(f"누락 문항 ID: {missing_ids}")
    if extra_ids:
        errors.append(f"예상 외 문항 ID: {extra_ids}")

    for r in row_list:
        qid = r.get("id", "<missing>")
        if r.get("run_error"):
            errors.append(f"{qid}: run 오류({r['run_error']})")
        if r.get("eval_errors"):
            errors.append(f"{qid}: evaluator 오류({r['eval_errors']})")

        for metric in required_metrics:
            val = r.get(metric)
            if not _is_finite_number(val) or not (0.0 <= float(val) <= 1.0):
                errors.append(f"{qid}: 지표 '{metric}' 비정상 값({val})")

        if "avg" in r:
            avg_val = r["avg"]
            if not _is_finite_number(avg_val) or not (0.0 <= float(avg_val) <= 1.0):
                errors.append(f"{qid}: 지표 'avg' 비정상 값({avg_val})")

        lat = r.get("latency_sec") if "latency_sec" in r else r.get("latency")
        if not _is_finite_number(lat) or float(lat) <= 0.0:
            errors.append(f"{qid}: latency_sec 비정상({lat})")

        tok = r.get("total_tokens") if "total_tokens" in r else r.get("tokens")
        if not _is_finite_number(tok) or float(tok) <= 0.0:
            errors.append(f"{qid}: total_tokens 비정상({tok})")

    return len(errors) == 0, errors


def rows_to_score_map(rows: Sequence[dict[str, Any]] | dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """검증된 행 리스트를 문항 ID 기준 딕셔너리로 변환합니다(반올림 없는 원시 수치 보존)."""
    out: dict[str, dict[str, Any]] = {}
    for r in _normalize_rows_input(rows):
        qid = r["id"]
        lat = r.get("latency_sec") if "latency_sec" in r else r.get("latency")
        tok = r.get("total_tokens") if "total_tokens" in r else r.get("tokens")
        kw, cite, abst, grd = r.get("kw"), r.get("cite"), r.get("abstain"), r.get("ground")
        raw_avg = (
            (float(kw) + float(cite) + float(abst) + float(grd)) / 4.0
            if all(_is_finite_number(v) for v in (kw, cite, abst, grd))
            else r.get("avg")
        )
        out[qid] = {
            "id": qid,
            "kw": kw,
            "cite": cite,
            "abstain": abst,
            "ground": grd,
            "avg": raw_avg,
            "latency_sec": lat,
            "total_tokens": tok,
            "latency": lat,
            "tokens": tok,
        }
    return out


def evaluate_dev_gate(
    name: str,
    baseline_rows: Sequence[dict[str, Any]] | dict[str, dict[str, Any]],
    cand_rows: Sequence[dict[str, Any]] | dict[str, dict[str, Any]],
    expected_ids: Sequence[str] = DEV_EXPECTED_IDS,
    max_avg_latency_sec: float = MAX_AVG_LATENCY_SEC,
    max_avg_tokens: int | float = MAX_AVG_TOKENS,
    critical_qids: Iterable[str] = CRITICAL_QIDS,
) -> dict[str, Any]:
    """결과 완전성·유한성 검증 → 문항×지표 개별 회귀 → VETO → 원시 수치(Raw Float) 운영 예산 비교 순으로 판정합니다."""
    base_ok, base_errs = validate_experiment_results(baseline_rows, expected_ids)
    cand_ok, cand_errs = validate_experiment_results(cand_rows, expected_ids)
    all_errs = [f"기준선:{e}" for e in base_errs] + [f"후보:{e}" for e in cand_errs]
    budgets_ok = all(_is_finite_number(x) and float(x) > 0 for x in (max_avg_latency_sec, max_avg_tokens))
    if not budgets_ok:
        all_errs.append("운영 예산은 양의 유한한 수여야 합니다.")
    if not (base_ok and cand_ok and budgets_ok):
        return {
            "후보안": name,
            "기준선 평균(4지표)": float("nan"),
            "후보 평균(4지표)": float("nan"),
            "후보 근거성": float("nan"),
            "개선 항목 (▲)": "검증 실패",
            "회귀 항목 (▼)": "검증 실패",
            "평균 지연(s)": float("nan"),
            "평균 토큰": float("nan"),
            "Dev 조건부 판정": "HOLD (결과 완전성/유한성 검증 실패: " + "; ".join(all_errs[:2]) + ")",
            "_passed": False,
            "_validation_errors": all_errs,
            "_raw_means": {},
        }

    baseline_map = rows_to_score_map(baseline_rows)
    cand_map = rows_to_score_map(cand_rows)
    crit_set = set(critical_qids)
    improved_cells, regressed_cells, veto_reasons = [], [], []

    for qid in sorted(expected_ids):
        for metric in QUALITY_METRICS:
            b_val = float(baseline_map[qid][metric])
            c_val = float(cand_map[qid][metric])
            if c_val > b_val:
                improved_cells.append(f"{qid}:{metric}({b_val}→{c_val})")
            elif c_val < b_val:
                regressed_cells.append(f"{qid}:{metric}({b_val}→{c_val})")
                if metric == "ground":
                    veto_reasons.append(f"VETO(근거성 회귀: {qid})")
                if metric == "cite" and qid in crit_set:
                    veto_reasons.append(f"VETO(핵심 인용 회귀: {qid})")

    n = len(expected_ids)
    raw_avg_base = sum(float(baseline_map[q]["avg"]) for q in expected_ids) / n
    raw_avg_cand = sum(float(cand_map[q]["avg"]) for q in expected_ids) / n
    raw_avg_ground = sum(float(cand_map[q]["ground"]) for q in expected_ids) / n
    raw_avg_lat = sum(float(cand_map[q]["latency_sec"]) for q in expected_ids) / n
    raw_avg_tok = sum(float(cand_map[q]["total_tokens"]) for q in expected_ids) / n

    if raw_avg_lat > float(max_avg_latency_sec):
        veto_reasons.append(f"지연 예산 초과({raw_avg_lat:.6f}s > {max_avg_latency_sec}s)")
    if raw_avg_tok > float(max_avg_tokens):
        veto_reasons.append(f"토큰 예산 초과({raw_avg_tok:.3f} > {max_avg_tokens})")

    if veto_reasons:
        decision = "HOLD (" + "; ".join(veto_reasons[:2]) + ")"
        provisional_passed = False
    elif regressed_cells:
        decision = f"HOLD (개별 지표 회귀 {len(regressed_cells)}건)"
        provisional_passed = False
    elif raw_avg_cand < raw_avg_base:
        decision = f"HOLD (평균 점수 하락: {raw_avg_cand:.6f} < {raw_avg_base:.6f})"
        provisional_passed = False
    else:
        decision = "PROVISIONAL_SHIP (Dev 통과 → 회귀·Holdout 대기)"
        provisional_passed = True

    return {
        "후보안": name,
        "기준선 평균(4지표)": round(raw_avg_base, 3),
        "후보 평균(4지표)": round(raw_avg_cand, 3),
        "후보 근거성": round(raw_avg_ground, 3),
        "개선 항목 (▲)": ", ".join(improved_cells) or "없음",
        "회귀 항목 (▼)": ", ".join(regressed_cells) or "없음",
        "평균 지연(s)": round(raw_avg_lat, 3),
        "평균 토큰": round(raw_avg_tok, 1),
        "Dev 조건부 판정": decision,
        "_passed": provisional_passed,
        "_validation_errors": [],
        "_raw_means": {
            "avg_base": raw_avg_base,
            "avg_cand": raw_avg_cand,
            "avg_ground": raw_avg_ground,
            "latency_sec": raw_avg_lat,
            "total_tokens": raw_avg_tok,
        },
    }


def evaluate_regression_gate(
    reg_rows: Sequence[dict[str, Any]] | dict[str, dict[str, Any]],
    expected_ids: Sequence[str] = REG_EXPECTED_IDS,
    required_metrics: Sequence[str] = QUALITY_METRICS,
) -> dict[str, Any]:
    """2단계 회귀 게이트(9문항): 완전성·유한성 검증 후 전 문항×전 지표 원시 점수 1.0 통과를 요구합니다."""
    ok, errs = validate_experiment_results(reg_rows, expected_ids, required_metrics)
    if not ok:
        return {
            "passed": False,
            "decision": "HOLD (회귀 결과 검증 실패: " + "; ".join(errs[:2]) + ")",
            "failed_cells": [],
            "validation_errors": errs,
        }

    row_map = rows_to_score_map(reg_rows)
    failed_cells = [
        f"{qid}:{m}({row_map[qid][m]})"
        for qid in sorted(expected_ids)
        for m in required_metrics
        if float(row_map[qid][m]) < 1.0
    ]
    passed = len(failed_cells) == 0
    return {
        "passed": passed,
        "decision": (
            f"PASS ({len(expected_ids)}/{len(expected_ids)} 전 지표 1.0)"
            if passed
            else f"HOLD (미충족 지표 {len(failed_cells)}건: {', '.join(failed_cells[:3])})"
        ),
        "failed_cells": failed_cells,
        "validation_errors": [],
    }


def evaluate_holdout_gate(
    holdout_rows: Sequence[dict[str, Any]] | dict[str, dict[str, Any]],
    expected_ids: Sequence[str] = HOLDOUT_EXPECTED_IDS,
    max_avg_latency_sec: float = MAX_AVG_LATENCY_SEC,
    max_avg_tokens: int | float = MAX_AVG_TOKENS,
    required_metrics: Sequence[str] = QUALITY_METRICS,
) -> dict[str, Any]:
    """3단계 Holdout 게이트(4문항): 완전성·유한성 검증 후 전 문항×전 지표 원시 점수 1.0 + 원시 평균 예산 준수를 요구합니다."""
    ok, errs = validate_experiment_results(holdout_rows, expected_ids, required_metrics)
    if not all(_is_finite_number(x) and float(x) > 0 for x in (max_avg_latency_sec, max_avg_tokens)):
        ok = False
        errs.append("운영 예산은 양의 유한한 수여야 합니다.")
    if not ok:
        return {
            "passed": False,
            "decision": "HOLD (Holdout 결과 검증 실패: " + "; ".join(errs[:2]) + ")",
            "failed_cells": [],
            "means": {},
            "raw_means": {},
            "validation_errors": errs,
        }

    row_map = rows_to_score_map(holdout_rows)
    failed_cells = [
        f"{qid}:{m}({row_map[qid][m]})"
        for qid in sorted(expected_ids)
        for m in required_metrics
        if float(row_map[qid][m]) < 1.0
    ]

    n = len(expected_ids)
    raw_h_kw = sum(float(row_map[q]["kw"]) for q in expected_ids) / n
    raw_h_cite = sum(float(row_map[q]["cite"]) for q in expected_ids) / n
    raw_h_abst = sum(float(row_map[q]["abstain"]) for q in expected_ids) / n
    raw_h_grd = sum(float(row_map[q]["ground"]) for q in expected_ids) / n
    raw_h_lat = sum(float(row_map[q]["latency_sec"]) for q in expected_ids) / n
    raw_h_tok = sum(float(row_map[q]["total_tokens"]) for q in expected_ids) / n

    reasons: list[str] = []
    if failed_cells:
        reasons.append(f"미충족 지표 {len(failed_cells)}건: {', '.join(failed_cells[:3])}")
    if raw_h_lat > float(max_avg_latency_sec):
        reasons.append(f"지연 예산 초과({raw_h_lat:.6f}s > {max_avg_latency_sec}s)")
    if raw_h_tok > float(max_avg_tokens):
        reasons.append(f"토큰 예산 초과({raw_h_tok:.3f} > {max_avg_tokens})")

    passed = len(reasons) == 0
    return {
        "passed": passed,
        "decision": f"PASS ({n}/{n} 전 지표 1.0 + 예산 준수)" if passed else f"HOLD ({'; '.join(reasons[:2])})",
        "failed_cells": failed_cells,
        "means": {
            "kw": round(raw_h_kw, 3),
            "cite": round(raw_h_cite, 3),
            "abstain": round(raw_h_abst, 3),
            "ground": round(raw_h_grd, 3),
            "latency_sec": round(raw_h_lat, 3),
            "total_tokens": round(raw_h_tok, 1),
        },
        "raw_means": {
            "kw": raw_h_kw,
            "cite": raw_h_cite,
            "abstain": raw_h_abst,
            "ground": raw_h_grd,
            "latency_sec": raw_h_lat,
            "total_tokens": raw_h_tok,
        },
        "validation_errors": [],
    }


def evaluate_final_release_gate(dev_passed: bool, reg_passed: bool, holdout_passed: bool) -> str:
    """3단계(Dev · Regression · Holdout) AND 결합 최종 배포 판정."""
    if dev_passed and reg_passed and holdout_passed:
        return "FINAL_SHIP (최종 배포 승인)"
    return "FINAL_HOLD (최종 보류 — 미충족 게이트 확인 필요)"


# ---------------------------------------------------------------------------
# 6. 안전한 회귀·Holdout·최종 배포 요약 표 생성기 (불완전 결과 주입 시 예외 0건 보장)
# ---------------------------------------------------------------------------


def build_regression_gate_report(
    reg_rows: Sequence[dict[str, Any]] | dict[str, dict[str, Any]],
    expected_ids: Sequence[str] = REG_EXPECTED_IDS,
    required_metrics: Sequence[str] = QUALITY_METRICS,
) -> dict[str, Any]:
    """회귀 실험 행을 검증·집계하고 REG01 누락 등 불완전 결과에서도 예외 없이 DataFrame과 요약을 반환합니다."""
    row_list = _normalize_rows_input(reg_rows)
    reg_gate = evaluate_regression_gate(row_list, expected_ids=expected_ids, required_metrics=required_metrics)

    df_records = [
        {
            "id": str(r.get("id", "")),
            "keyword_accuracy": r.get("kw"),
            "citation_accuracy": r.get("cite"),
            "abstain_accuracy": r.get("abstain"),
            "llm_groundedness": r.get("ground"),
            "latency_sec": r.get("latency_sec"),
            "total_tokens": r.get("total_tokens"),
            "answer_preview": str(r.get("answer_full") or "")[:62] + "...",
        }
        for r in row_list
    ]
    reg_df = (
        pd.DataFrame(df_records).sort_values("id").reset_index(drop=True)
        if df_records
        else pd.DataFrame(
            columns=[
                "id",
                "keyword_accuracy",
                "citation_accuracy",
                "abstain_accuracy",
                "llm_groundedness",
                "latency_sec",
                "total_tokens",
                "answer_preview",
            ]
        )
    )

    reg01_matches = [r for r in row_list if r.get("id") == "REG01"]
    reg01_row = reg01_matches[0] if reg01_matches else None

    if reg_gate["validation_errors"]:
        err_msg = "; ".join(reg_gate["validation_errors"][:2])
        summary_text = f"검증 실패 ({err_msg}) | {reg_gate['decision']}"
    elif reg01_row is not None:
        summary_text = (
            f"REG01 kw={reg01_row.get('kw')}, cite={reg01_row.get('cite')}, "
            f"ground={reg01_row.get('ground')} | {reg_gate['decision']}"
        )
    else:
        summary_text = f"REG01 행 없음 | {reg_gate['decision']}"

    return {
        "gate": reg_gate,
        "passed": bool(reg_gate["passed"]),
        "df": reg_df,
        "reg01_row": reg01_row,
        "summary_text": summary_text,
    }


def build_final_release_summary_table(
    *,
    dev_passed: bool,
    dev_summary: str,
    reg_passed: bool,
    reg_summary: str,
    holdout_rows: Sequence[dict[str, Any]] | dict[str, dict[str, Any]],
    index_fp: str,
    dev_hash: str,
    reg_hash: str,
    holdout_hash: str,
    expected_holdout_ids: Sequence[str] = HOLDOUT_EXPECTED_IDS,
    max_avg_latency_sec: float = MAX_AVG_LATENCY_SEC,
    max_avg_tokens: int | float = MAX_AVG_TOKENS,
) -> dict[str, Any]:
    """Holdout 게이트와 3단계 최종 통합 판정표를 예외 없이 생성합니다."""
    row_list = _normalize_rows_input(holdout_rows)
    holdout_gate = evaluate_holdout_gate(
        row_list,
        expected_ids=expected_holdout_ids,
        max_avg_latency_sec=max_avg_latency_sec,
        max_avg_tokens=max_avg_tokens,
    )
    holdout_passed = bool(holdout_gate["passed"])

    final_release_decision = evaluate_final_release_gate(
        bool(dev_passed), bool(reg_passed), holdout_passed
    )

    h_records = [
        {
            "id": str(r.get("id", "")),
            "should_abstain": r.get("should_abstain"),
            "keyword_acc": r.get("kw"),
            "citation_acc": r.get("cite"),
            "abstain_acc": r.get("abstain"),
            "groundedness": r.get("ground"),
            "latency_sec": r.get("latency_sec"),
            "total_tokens": r.get("total_tokens"),
            "answer_preview": str(r.get("answer_full") or "")[:65] + "...",
        }
        for r in row_list
    ]
    holdout_df = (
        pd.DataFrame(h_records).sort_values("id").reset_index(drop=True)
        if h_records
        else pd.DataFrame(
            columns=[
                "id",
                "should_abstain",
                "keyword_acc",
                "citation_acc",
                "abstain_acc",
                "groundedness",
                "latency_sec",
                "total_tokens",
                "answer_preview",
            ]
        )
    )

    hm = holdout_gate.get("means") or {}
    if holdout_gate["validation_errors"] or not hm:
        err_msg = (
            "; ".join(holdout_gate["validation_errors"][:2])
            if holdout_gate["validation_errors"]
            else "집계 수치 없음"
        )
        holdout_summary = f"검증 실패 ({err_msg}) | {holdout_gate['decision']}"
        holdout_status_line = f"[Holdout 성적표] 검증 실패 ({err_msg}) | 판정={holdout_gate['decision']}"
    else:
        holdout_summary = (
            f"kw={hm['kw']:.3f}, cite={hm['cite']:.3f}, abst={hm['abstain']:.3f}, "
            f"ground={hm['ground']:.3f}, lat={hm['latency_sec']:.3f}s, tok={hm['total_tokens']:.1f} | {holdout_gate['decision']}"
        )
        holdout_status_line = (
            f"[Holdout 성적표] kw={hm['kw']:.3f} | cite={hm['cite']:.3f} | abst={hm['abstain']:.3f} | "
            f"ground={hm['ground']:.3f} | lat={hm['latency_sec']:.3f}s | tok={hm['total_tokens']:.1f} | 판정={holdout_gate['decision']}"
        )

    final_gate_df = pd.DataFrame(
        [
            {
                "게이트 단계": "1. Dev 조건부 게이트 (8문항, 완전성+4지표+예산)",
                "결과": "PASS (PROVISIONAL)" if dev_passed else "FAIL",
                "근거 요약": dev_summary,
            },
            {
                "게이트 단계": "2. Regression 게이트 (Dev 8 + REG01 = 9문항)",
                "결과": "PASS" if reg_passed else "FAIL",
                "근거 요약": reg_summary,
            },
            {
                "게이트 단계": "3. Holdout 최종 게이트 (Q09~Q12, 사후 면제 없음)",
                "결과": "PASS" if holdout_passed else "FAIL",
                "근거 요약": holdout_summary,
            },
            {
                "게이트 단계": "▶ 최종 통합 배포 판정",
                "결과": final_release_decision,
                "근거 요약": f"index_fp={index_fp} | dev={dev_hash} | reg={reg_hash} | holdout={holdout_hash}",
            },
        ]
    )

    return {
        "holdout_gate": holdout_gate,
        "holdout_passed": holdout_passed,
        "holdout_df": holdout_df,
        "holdout_summary": holdout_summary,
        "holdout_status_line": holdout_status_line,
        "final_release_decision": final_release_decision,
        "final_gate_df": final_gate_df,
    }


# ---------------------------------------------------------------------------
# 7. 공통 오프라인 반례 검증 스위트 (인용 · 보류 · 원시 수치 경계 · 불완전 결과 표)
# ---------------------------------------------------------------------------


def run_evaluator_negative_tests(dev_items: list[dict[str, Any]]) -> None:
    """엄격 4요소 인용 · 표준 보류 · 독립 합성 부정 동의어 핵심 반례를 오프라인 assert로 검증합니다."""
    q04_item = next(x for x in dev_items if x["id"] == "Q04")
    q07_item = next(x for x in dev_items if x["id"] == "Q07")
    fields = (
        "target_model",
        "target_version",
        "expected_source",
        "expected_pages",
        "must_include",
        "must_not_include",
        "should_abstain",
    )
    ex_q04 = SimpleNamespace(
        inputs={"id": "Q04", "question": q04_item["question"]},
        outputs={k: q04_item[k] for k in fields},
    )
    ex_q07 = SimpleNamespace(
        inputs={"id": "Q07", "question": q07_item["question"]},
        outputs={k: q07_item[k] for k in fields},
    )

    # 정상 4요소 대조 및 4대 반례
    assert (
        citation_accuracy(
            SimpleNamespace(
                outputs={"answer": "다회용 보냉백 지원, 1년 [freshmarket_p100_guide_v2.pdf | P100 | v2.0 | 1,2쪽]"}
            ),
            ex_q04,
        )["score"]
        == 1.0
    ), "정상 4요소 인용이 1.0이 아닙니다!"

    for bad_cit in (
        "보냉백 지원, 1년 [freshmarket_p100_guide_v2.pdf | 1,2쪽]",
        "보냉백 지원, 1년 [freshmarket_p100_guide_v2.pdf | P100 B200 | v2.0 | 1,2쪽]",
        "보냉백 지원, 1년 [freshmarket_p100_guide_v2.pdf | P100 | v2.0 | 1,2쪽, 99-98쪽]",
        "보냉백 지원, 1년 [freshmarket_p100_guide_v2.pdf | B200 | v2.0 | 1,2,99쪽]",
    ):
        r = citation_accuracy(SimpleNamespace(outputs={"answer": bad_cit}), ex_q04)
        assert r["score"] == 0.0, f"인용 반례 미차단({r}): {bad_cit}"

    # 정상 표준 보류 대조 및 혼합 보류 반례
    pure_run = SimpleNamespace(
        outputs={
            "answer": "제공된 문서에서 확인할 수 없어 답변을 보류합니다. 자세한 사항은 고객센터로 문의해 주세요.",
            "abstained": True,
        }
    )
    assert abstain_accuracy(pure_run, ex_q07)["score"] == 1.0
    assert keyword_accuracy(pure_run, ex_q07)["score"] == 1.0
    assert citation_accuracy(pure_run, ex_q07)["score"] == 1.0

    for bad_abs in (
        "답변을 보류합니다.\n- 미확보 하위 항목: 전용 앱은 자동 재주문을 지원합니다.",
        "답변을 보류합니다. 전용 앱은 자동 재주문이 돼요.",
        "답변을 보류합니다. 전용 앱은 자동 재주문을 지원하지 않습니다.",
        "답변을 보류합니다: 전용 앱은 모든 스마트 냉장고에서 자동 재주문을 지원합니다.",
        "답변을 보류하며 전용 앱은 모든 스마트 냉장고에서 자동 재주문을 지원합니다.",
        "답변을 보류합니다. 고객센터에서 다회용 보냉백을 무료로 추가 증정해 드립니다.",
    ):
        r_bad = SimpleNamespace(outputs={"answer": bad_abs, "abstained": True})
        assert abstain_accuracy(r_bad, ex_q07)["score"] == 0.0, f"보류 반례 미차단: {bad_abs}"
        assert keyword_accuracy(r_bad, ex_q07)["score"] == 0.0, f"키워드 반례 미차단: {bad_abs}"

    # 빈 답변 + abstained=True -> keyword/citation/abstain 세 지표 모두 0.0
    empty_run = SimpleNamespace(outputs={"answer": "", "abstained": True})
    assert keyword_accuracy(empty_run, ex_q07)["score"] == 0.0, "빈 답변 keyword 미차단!"
    assert citation_accuracy(empty_run, ex_q07)["score"] == 0.0, "빈 답변 citation 미차단!"
    assert abstain_accuracy(empty_run, ex_q07)["score"] == 0.0, "빈 답변 abstain 미차단!"

    # 플래그/본문 모순 (보류 본문 + abstained=False) -> keyword/abstain 0.0, citation(허위 출처 없음) 1.0
    contra_run = SimpleNamespace(
        outputs={"answer": "제공된 문서에서 확인할 수 없어 답변을 보류합니다.", "abstained": False}
    )
    assert abstain_accuracy(contra_run, ex_q07)["score"] == 0.0, "플래그 모순 abstain 미차단!"
    assert keyword_accuracy(contra_run, ex_q07)["score"] == 0.0, "플래그 모순 keyword 미차단!"
    assert (
        citation_accuracy(contra_run, ex_q07)["score"] == 1.0
    ), "가짜 출처 없는 보류 문장의 citation은 1.0이어야 합니다!"

    # Holdout과 무관한 독립 합성 픽스처로 부정 동의어 및 무관한 '없' 차단 검증
    synth_neg_ex = SimpleNamespace(
        inputs={"id": "DEV_SYNTH_NEG", "question": "프레시패스 P100이 무인택배함 냉동 보관 기능을 지원하나요?"},
        outputs={
            "target_model": "P100",
            "target_version": "v2.0",
            "expected_source": "freshmarket_p100_guide_v2.pdf",
            "expected_pages": [3],
            "must_include": ["미지원"],
            "must_not_include": ["기본 제공"],
            "should_abstain": False,
        },
    )
    assert (
        keyword_completeness(
            SimpleNamespace(
                outputs={"answer": "P100은 무인택배함 냉동 보관 기능을 지원합니다. 별도 온도 설정은 필요 없습니다."}
            ),
            synth_neg_ex,
        )["score"]
        == 0.0
    )
    assert (
        keyword_completeness(
            SimpleNamespace(outputs={"answer": "P100은 무인택배함 냉동 보관 기능을 지원하지 않습니다."}),
            synth_neg_ex,
        )["score"]
        == 1.0
    )

    print("[PASS] 엄격 4요소 인용 · 표준 보류 · 빈 답변/플래그 모순 · 합성 부정 동의어 반례 테스트 통과!")


def run_gate_boundary_negative_tests() -> None:
    """원시 수치(Raw Float) 예산·품질 경계 5대 반례 및 불완전 결과 종단 표 생성을 검증합니다."""

    def _rows(
        ids: Sequence[str], latency_sec: float = 4.0, total_tokens: int = 2000
    ) -> list[dict[str, Any]]:
        return [
            {
                "id": qid,
                "should_abstain": qid in {"Q07", "Q08", "Q12"},
                "kw": 1.0,
                "cite": 1.0,
                "abstain": 1.0,
                "ground": 1.0,
                "avg": 1.0,
                "latency_sec": latency_sec,
                "total_tokens": total_tokens,
                "answer_full": "정상 답변",
            }
            for qid in ids
        ]

    # 양성 대조: 정확히 경계값(4.000s, 2000 tok, 전 셀 1.0) -> PASS
    base_exact = _rows(DEV_EXPECTED_IDS, latency_sec=4.0, total_tokens=2000)
    cand_exact = _rows(DEV_EXPECTED_IDS, latency_sec=4.0, total_tokens=2000)
    assert evaluate_dev_gate("exact_dev", base_exact, cand_exact)["_passed"] is True
    hold_exact = _rows(HOLDOUT_EXPECTED_IDS, latency_sec=4.0, total_tokens=2000)
    assert evaluate_holdout_gate(hold_exact)["passed"] is True

    # 경계 반례 1: Dev 8개 중 1개 2001 tok (원시 평균 2000.125 > 2000) -> HOLD
    cand_tok_over = _rows(DEV_EXPECTED_IDS, latency_sec=4.0, total_tokens=2000)
    cand_tok_over[0]["total_tokens"] = 2001
    res_dev_tok = evaluate_dev_gate("dev_tok_2000_125", base_exact, cand_tok_over)
    assert (not res_dev_tok["_passed"]) and "토큰 예산 초과" in res_dev_tok["Dev 조건부 판정"]

    # 경계 반례 2: Holdout 4개 중 1개 2001 tok (원시 평균 2000.25 > 2000) -> HOLD
    hold_tok_over = _rows(HOLDOUT_EXPECTED_IDS, latency_sec=4.0, total_tokens=2000)
    hold_tok_over[0]["total_tokens"] = 2001
    res_hold_tok = evaluate_holdout_gate(hold_tok_over)
    assert (not res_hold_tok["passed"]) and "토큰 예산 초과" in res_hold_tok["decision"]

    # 경계 반례 3: Dev 8개 중 1개 4.001s (원시 평균 4.000125s > 4.0s) -> HOLD
    cand_lat_over = _rows(DEV_EXPECTED_IDS, latency_sec=4.0, total_tokens=2000)
    cand_lat_over[0]["latency_sec"] = 4.001
    res_dev_lat = evaluate_dev_gate("dev_lat_4_000125", base_exact, cand_lat_over)
    assert (not res_dev_lat["_passed"]) and "지연 예산 초과" in res_dev_lat["Dev 조건부 판정"]

    # 경계 반례 4: Holdout 4개 중 1개 4.001s (원시 평균 4.00025s > 4.0s) -> HOLD
    hold_lat_over = _rows(HOLDOUT_EXPECTED_IDS, latency_sec=4.0, total_tokens=2000)
    hold_lat_over[0]["latency_sec"] = 4.001
    res_hold_lat = evaluate_holdout_gate(hold_lat_over)
    assert (not res_hold_lat["passed"]) and "지연 예산 초과" in res_hold_lat["decision"]

    # 경계 반례 5: Holdout 1문항 kw=0.999 (원시 평균 0.99975, 반올림 시 1.000) -> HOLD & FINAL_HOLD
    hold_kw_sub1 = _rows(HOLDOUT_EXPECTED_IDS, latency_sec=2.0, total_tokens=1500)
    hold_kw_sub1[0]["kw"] = 0.999
    hold_kw_sub1[0]["avg"] = 0.99975
    res_hold_kw = evaluate_holdout_gate(hold_kw_sub1)
    assert (not res_hold_kw["passed"]) and "Q09:kw(0.999)" in res_hold_kw["decision"]
    assert evaluate_final_release_gate(True, True, res_hold_kw["passed"]).startswith("FINAL_HOLD")

    # 불완전 결과 종단 표 생성 반례: ① REG01 누락 8행, ② 부분 Holdout(Q11 1행) -> 예외 0건 + FINAL_HOLD
    reg_missing_report = build_regression_gate_report(_rows(DEV_EXPECTED_IDS))
    assert (not reg_missing_report["passed"]) and reg_missing_report["reg01_row"] is None

    partial_q11_only = [r for r in _rows(HOLDOUT_EXPECTED_IDS) if r["id"] == "Q11"]
    e2e_partial = build_final_release_summary_table(
        dev_passed=True,
        dev_summary="PROVISIONAL_SHIP",
        reg_passed=True,
        reg_summary="PASS (9/9 전 지표 1.0)",
        holdout_rows=partial_q11_only,
        index_fp="test_fp",
        dev_hash="dev_h",
        reg_hash="reg_h",
        holdout_hash="hold_h",
    )
    assert e2e_partial["holdout_passed"] is False
    assert e2e_partial["final_release_decision"].startswith("FINAL_HOLD")
    assert len(e2e_partial["final_gate_df"]) == 4
    assert str(e2e_partial["final_gate_df"].iloc[-1]["결과"]).startswith("FINAL_HOLD")


def run_evaluator_unit_tests(dev_items: list[dict[str, Any]] | None = None) -> None:
    """데이터셋 동기화 · 4요소 인용/보류 반례 · 원시 수치 경계 테스트를 일괄 실행합니다."""
    if dev_items is None:
        ds_file = Path(__file__).resolve().parents[2] / "data" / "eval" / "rag_golden_dataset.json"
        all_items = json.loads(ds_file.read_text(encoding="utf-8"))
        dev_items = [x for x in all_items if x["split"] == "dev"]
    run_dataset_sync_unit_tests(dev_items)
    run_evaluator_negative_tests(dev_items)
    run_gate_boundary_negative_tests()
