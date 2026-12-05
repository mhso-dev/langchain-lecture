"""PostgreSQL 비동기 커넥션 풀 및 격리 스키마(`DAYPILOT_DB_SCHEMA`) 초기화 모듈."""

from __future__ import annotations

import os
import re

from psycopg import sql
from psycopg_pool import AsyncConnectionPool

DEFAULT_POSTGRES_URI = "postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm"
SCHEMA_NAME_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")


def get_postgres_uri() -> str:
    return os.environ.get("COURSE_POSTGRES_URI", DEFAULT_POSTGRES_URI)


def get_db_schema() -> str:
    schema = os.environ.get("DAYPILOT_DB_SCHEMA", "daypilot_dev")
    if not SCHEMA_NAME_RE.match(schema):
        raise ValueError(f"유효하지 않은 DAYPILOT_DB_SCHEMA 값입니다: {schema}")
    return schema


async def create_db_pool(
    conninfo: str | None = None,
    min_size: int = 1,
    max_size: int = 10,
) -> AsyncConnectionPool:
    uri = conninfo or get_postgres_uri()
    pool = AsyncConnectionPool(conninfo=uri, min_size=min_size, max_size=max_size, open=False)
    await pool.open(wait=True)
    return pool


async def init_db_schema(pool: AsyncConnectionPool, schema: str | None = None) -> str:
    """지정된 스키마와 DayPilot 4대 핵심 테이블을 멱등적으로 생성한다."""
    target_schema = schema or get_db_schema()
    if not SCHEMA_NAME_RE.match(target_schema):
        raise ValueError(f"유효하지 않은 스키마 식별자입니다: {target_schema}")

    ident = sql.Identifier(target_schema)
    statements = [
        sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(ident),
        sql.SQL(
            """
            CREATE TABLE IF NOT EXISTS {}.goals (
                id UUID PRIMARY KEY,
                user_id TEXT NOT NULL,
                goal_title TEXT NOT NULL,
                target_date DATE NOT NULL,
                daily_focus_hours NUMERIC(4, 1) NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        ).format(ident),
        sql.SQL(
            """
            CREATE TABLE IF NOT EXISTS {}.tasks (
                id UUID PRIMARY KEY,
                user_id TEXT NOT NULL,
                goal_id UUID NULL REFERENCES {}.goals(id) ON DELETE SET NULL,
                title TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('TODO', 'IN_PROGRESS', 'DONE')),
                priority TEXT NOT NULL CHECK (priority IN ('LOW', 'MEDIUM', 'HIGH')),
                estimated_minutes INTEGER NOT NULL CHECK (estimated_minutes > 0),
                due_date DATE NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        ).format(ident, ident),
        sql.SQL(
            """
            CREATE TABLE IF NOT EXISTS {}.time_blocks (
                id UUID PRIMARY KEY,
                user_id TEXT NOT NULL,
                task_id UUID NULL REFERENCES {}.tasks(id) ON DELETE SET NULL,
                title TEXT NOT NULL,
                start_at TIMESTAMPTZ NOT NULL,
                end_at TIMESTAMPTZ NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                CHECK (end_at > start_at)
            )
            """
        ).format(ident, ident),
        sql.SQL(
            """
            CREATE TABLE IF NOT EXISTS {}.pending_confirmations (
                id UUID PRIMARY KEY,
                user_id TEXT NOT NULL,
                action_type TEXT NOT NULL,
                target_task_ids JSONB NOT NULL,
                reason TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED')),
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                resolved_at TIMESTAMPTZ NULL
            )
            """
        ).format(ident),
        sql.SQL("CREATE INDEX IF NOT EXISTS idx_tasks_user_status ON {}.tasks (user_id, status)").format(ident),
        sql.SQL("CREATE INDEX IF NOT EXISTS idx_blocks_user_start ON {}.time_blocks (user_id, start_at)").format(ident),
    ]

    async with pool.connection() as conn:
        async with conn.cursor() as cur:
            for stmt in statements:
                await cur.execute(stmt)
        await conn.commit()
    return target_schema


async def reset_test_schema_tables(pool: AsyncConnectionPool, schema: str = "daypilot_test") -> None:
    """테스트 전용 스키마의 4개 테이블 데이터만 안전하게 초기화한다."""
    if not schema.endswith("_test"):
        raise PermissionError("reset_test_schema_tables는 *_test 스키마에서만 허용됩니다.")
    ident = sql.Identifier(schema)
    async with pool.connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                sql.SQL(
                    "TRUNCATE {}.pending_confirmations, {}.time_blocks, {}.tasks, {}.goals RESTART IDENTITY CASCADE"
                ).format(ident, ident, ident, ident)
            )
        await conn.commit()
