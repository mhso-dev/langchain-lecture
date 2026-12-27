"""공통 실습 유틸리티: 어디서 노트북을 실행하든 저장소 루트의 .env와 data/ 경로를 안전하게 찾습니다."""

from pathlib import Path
from dotenv import load_dotenv


def get_project_root() -> Path:
    """현재 파일 위치 기준으로 저장소 루트 경로를 반환합니다."""
    return Path(__file__).resolve().parents[2]


def load_course_env(override: bool = False) -> Path:
    """저장소 루트의 .env 파일을 로드하고 루트 경로를 반환합니다."""
    root = get_project_root()
    env_path = root / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=override)
    else:
        load_dotenv(override=override)
    return root


def get_data_dir() -> Path:
    """공통 실습 데이터 폴더(data/)의 절대 경로를 반환합니다."""
    return get_project_root() / "data"


# ---------------------------------------------------------------------------
# V12 공용 노트북 도우미 지연(lazy) 재노출: `from langchain_lecture import soft_check`처럼 짧게 쓸 수 있습니다.
# 패키지를 import할 때 무거운 의존성(langgraph 등)을 미리 불러오지 않도록, 실제로 이름을 쓸 때만 불러옵니다.
# ---------------------------------------------------------------------------
_LAZY_NB_HELPERS = (
    "soft_check",
    "soft_check_report",
    "decide",
    "decide_many",
    "make_decision_dict",
    "fetch_trace_tree",
    "wait_for_roots",
    "load_course_app",
    "sum_input_tokens",
    "extract_usage",
    "load_json_data",
    "seed_store_from_json",
    "setup_korean_matplotlib",
)
# Unit 07-15b TypeSafe Jev 실습 도우미: `from langchain_lecture import make_jev_classifier`
_LAZY_JEV_LAB = (
    "make_jev_classifier",
    "choice_prob_sum",
    "score_prob_sum",
    "choice_confidence",
    "score_confidence",
)

__all__ = [
    "get_project_root",
    "load_course_env",
    "get_data_dir",
    *_LAZY_NB_HELPERS,
    *_LAZY_JEV_LAB,
]


def __getattr__(name: str):
    if name in _LAZY_NB_HELPERS:
        from langchain_lecture import nb_helpers

        return getattr(nb_helpers, name)
    if name in _LAZY_JEV_LAB:
        from langchain_lecture import jev_lab

        return getattr(jev_lab, name)
    raise AttributeError(f"module 'langchain_lecture' has no attribute {name!r}")
