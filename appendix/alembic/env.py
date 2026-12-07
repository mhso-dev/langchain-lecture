"""Alembic 마이그레이션 런타임 설정 (환경변수 COURSE_POSTGRES_URI 우선 적용 및 격리 스키마 지원)."""

from __future__ import annotations

import os
from alembic import context
from sqlalchemy import create_engine, text

from appendix_lab import get_postgres_uri

config = context.config


def _get_sync_sqlalchemy_url() -> str:
    env_uri = os.environ.get("COURSE_POSTGRES_URI", "").strip()
    raw = env_uri or config.get_main_option("sqlalchemy.url") or get_postgres_uri()
    if raw.startswith("postgresql://"):
        return raw.replace("postgresql://", "postgresql+psycopg://", 1)
    return raw


def _get_target_schema() -> str:
    x_args = context.get_x_argument(as_dictionary=True)
    return x_args.get("schema") or os.environ.get("APPENDIX_ALEMBIC_SCHEMA", "appendix_alembic_lab")


def run_migrations_online() -> None:
    schema = _get_target_schema()
    engine = create_engine(_get_sync_sqlalchemy_url(), pool_pre_ping=True)
    with engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))
        connection.execute(text(f'SET LOCAL search_path TO "{schema}"'))
        context.configure(
            connection=connection,
            version_table_schema=schema,
            include_schemas=False,
        )
        context.run_migrations()
    engine.dispose()


run_migrations_online()
