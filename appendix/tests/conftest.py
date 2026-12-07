"""격리된 appendix/.venv 외부(예: 저장소 루트 .venv에서 bare pytest 실행 시)에서 수집 충돌을 방지합니다."""

from __future__ import annotations

import importlib.util

if importlib.util.find_spec("appendix_lab") is None:
    collect_ignore_glob = ["test_*.py"]
