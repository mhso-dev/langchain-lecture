"""V15 선택 심화 부록 공통 도우미 (appendix_lab).

루트 저장소(.venv)와 완전히 격리된 appendix/.venv에서 실행되며,
저장소 루트의 .env(OPENAI_API_KEY 등)와 data/ 자산을 안전하게 로드합니다.
"""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

DEFAULT_POSTGRES_URI = "postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm"


def get_appendix_root() -> Path:
    """appendix/ 워크스페이스 루트 경로를 반환합니다."""
    return Path(__file__).resolve().parents[2]


def get_repo_root() -> Path:
    """전체 교재 저장소 루트 경로를 반환합니다."""
    return get_appendix_root().parent


def load_appendix_env(override: bool = False) -> Path:
    """저장소 루트의 .env를 로드하고 appendix/ 루트 경로를 반환합니다."""
    repo_root = get_repo_root()
    for candidate in (get_appendix_root() / ".env", repo_root / ".env"):
        if candidate.exists():
            load_dotenv(candidate, override=override)
            break
    else:
        load_dotenv(override=override)
    os.environ.setdefault("LANGSMITH_TRACING", "false")
    return get_appendix_root()


def get_postgres_uri() -> str:
    """실습용 PostgreSQL(pgvector:pg16, 포트 15432) 접속 URI를 반환합니다."""
    return os.environ.get("COURSE_POSTGRES_URI", DEFAULT_POSTGRES_URI)


def get_runtime_dir(name: str) -> Path:
    """각 노트북·테스트 전용 임시 런타임 폴더(gitignored)를 생성해 반환합니다."""
    target = get_appendix_root() / "data" / "runtime" / name
    target.mkdir(parents=True, exist_ok=True)
    return target


def soft_check(condition: bool, label: str, detail: str = "") -> bool:
    """실제 LLM 호출 셀에서도 하드 assert 대신 안전하게 검증 결과를 출력합니다."""
    icon = "✅ PASS" if condition else "⚠️ CHECK"
    suffix = f" ({detail})" if detail else ""
    print(f"[{icon}] {label}{suffix}")
    return bool(condition)


from appendix_lab.pg_graphrag import SQLiteRecursiveGraphStore  # noqa: E402

__all__ = [
    "DEFAULT_POSTGRES_URI",
    "SQLiteRecursiveGraphStore",
    "get_appendix_root",
    "get_postgres_uri",
    "get_repo_root",
    "get_runtime_dir",
    "load_appendix_env",
    "soft_check",
]
