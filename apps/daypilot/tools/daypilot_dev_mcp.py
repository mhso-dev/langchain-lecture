#!/usr/bin/env python3
"""DayPilot 커스텀 MCPServer 개발 인스펙터 서버 (`daypilot-dev-inspector`)."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_SRC = PROJECT_ROOT / "backend" / "src"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("daypilot-dev-inspector")

DEFAULT_PG_URI = "postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm"

STATIC_DDL_COLUMNS: list[dict[str, Any]] = [
    {"table_name": "goals", "column_name": "id", "data_type": "uuid", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "goals", "column_name": "user_id", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "goals", "column_name": "goal_title", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "goals", "column_name": "target_date", "data_type": "date", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "goals", "column_name": "daily_focus_hours", "data_type": "numeric", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "tasks", "column_name": "id", "data_type": "uuid", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "tasks", "column_name": "user_id", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "tasks", "column_name": "goal_id", "data_type": "uuid", "is_nullable": "YES", "source": "static_ddl_fallback"},
    {"table_name": "tasks", "column_name": "title", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "tasks", "column_name": "status", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "tasks", "column_name": "priority", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "tasks", "column_name": "estimated_minutes", "data_type": "integer", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "tasks", "column_name": "due_date", "data_type": "date", "is_nullable": "YES", "source": "static_ddl_fallback"},
    {"table_name": "time_blocks", "column_name": "id", "data_type": "uuid", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "time_blocks", "column_name": "user_id", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "time_blocks", "column_name": "task_id", "data_type": "uuid", "is_nullable": "YES", "source": "static_ddl_fallback"},
    {"table_name": "time_blocks", "column_name": "title", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "time_blocks", "column_name": "start_at", "data_type": "timestamp with time zone", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "time_blocks", "column_name": "end_at", "data_type": "timestamp with time zone", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "pending_confirmations", "column_name": "id", "data_type": "uuid", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "pending_confirmations", "column_name": "user_id", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "pending_confirmations", "column_name": "action_type", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "pending_confirmations", "column_name": "target_task_ids", "data_type": "jsonb", "is_nullable": "NO", "source": "static_ddl_fallback"},
    {"table_name": "pending_confirmations", "column_name": "status", "data_type": "text", "is_nullable": "NO", "source": "static_ddl_fallback"},
]


def _extract_schema_ref(content_obj: dict[str, Any]) -> str | None:
    app_json = content_obj.get("application/json", {})
    schema = app_json.get("schema", {})
    if "$ref" in schema:
        return str(schema["$ref"]).split("/")[-1]
    if schema.get("type") == "array" and "$ref" in schema.get("items", {}):
        item_ref = str(schema["items"]["$ref"]).split("/")[-1]
        return f"list[{item_ref}]"
    return schema.get("type")


@mcp.tool()
def inspect_openapi_routes() -> dict[str, Any]:
    """FastAPI app.openapi()에서 엔드포인트 경로·메서드·요청/응답 스키마 요약을 반환한다."""
    from daypilot.api.app import app

    spec = app.openapi()
    routes: list[dict[str, Any]] = []
    for path, methods in sorted(spec.get("paths", {}).items()):
        for method, op in sorted(methods.items()):
            if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                continue
            req_ref = _extract_schema_ref(op.get("requestBody", {}).get("content", {}))
            responses = op.get("responses", {})
            ok_resp = responses.get("200") or responses.get("201") or {}
            resp_ref = _extract_schema_ref(ok_resp.get("content", {}))
            routes.append(
                {
                    "path": path,
                    "method": method.upper(),
                    "summary": op.get("summary", ""),
                    "request_schema": req_ref,
                    "response_schema": resp_ref,
                }
            )
    return {"title": spec.get("info", {}).get("title", "DayPilot API"), "route_count": len(routes), "routes": routes}


@mcp.tool()
def inspect_domain_glossary() -> dict[str, Any]:
    """AGENTS.md 보편 언어 사전 및 핵심 Enum 리터럴 목록을 반환한다."""
    from daypilot.schemas.models import ConfirmationStatus, TaskPriority, TaskStatus

    agents_md = PROJECT_ROOT / "AGENTS.md"
    glossary_terms: dict[str, str] = {}
    if agents_md.exists():
        pattern = re.compile(r"^-\s+\*\*`([A-Za-z]+)`\s*\(([^)]+)\)\*\*:\s*(.+)$", re.MULTILINE)
        for match in pattern.finditer(agents_md.read_text(encoding="utf-8")):
            glossary_terms[match.group(1)] = f"({match.group(2)}) {match.group(3).strip()}"

    return {
        "glossary": glossary_terms,
        "enums": {
            "TaskStatus": [item.value for item in TaskStatus],
            "TaskPriority": [item.value for item in TaskPriority],
            "ConfirmationStatus": [item.value for item in ConfirmationStatus],
        },
        "bulk_confirm_unfinished_threshold": 3,
        "timezone": "Asia/Seoul",
    }


@mcp.tool()
async def inspect_db_schema_columns(schema_name: str = "daypilot_dev") -> list[dict[str, Any]]:
    """PostgreSQL information_schema.columns 읽기 전용 조회(미연결 또는 빈 스키마 시 정적 DDL 폴백)."""
    if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", schema_name):
        raise ValueError(f"유효하지 않은 스키마 식별자입니다: {schema_name}")

    pg_uri = os.environ.get("COURSE_POSTGRES_URI", DEFAULT_PG_URI)
    try:
        import psycopg

        async with await psycopg.AsyncConnection.connect(pg_uri, autocommit=True) as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    SELECT table_name, column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_schema = %s
                    ORDER BY table_name, ordinal_position
                    """,
                    (schema_name,),
                )
                rows = await cur.fetchall()
                if rows:
                    return [
                        {
                            "table_name": r[0],
                            "column_name": r[1],
                            "data_type": r[2],
                            "is_nullable": r[3],
                            "source": "information_schema",
                        }
                        for r in rows
                    ]
    except Exception:
        pass

    return [dict(item, schema_name=schema_name) for item in STATIC_DDL_COLUMNS]


if __name__ == "__main__":
    mcp.run()
