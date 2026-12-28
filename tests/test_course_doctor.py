"""읽기 전용 자가진단 CLI (`scripts/doctor.py`) 및 `setup_korean_matplotlib` 단위 테스트."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCTOR_SCRIPT = PROJECT_ROOT / "scripts" / "doctor.py"


def _load_doctor_module() -> Any:
    spec = importlib.util.spec_from_file_location("course_doctor_mod", DOCTOR_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_masking_helpers_never_expose_raw_secrets() -> None:
    doctor = _load_doctor_module()

    raw_openai = "sk-proj-AbCdEf1234567890SecretTailXYZ"
    masked_openai = doctor.mask_secret(raw_openai)
    assert "SecretTailXYZ" not in masked_openai
    assert "AbCdEf" not in masked_openai
    assert masked_openai.startswith("sk-proj-****")
    assert f"길이 {len(raw_openai)}" in masked_openai

    raw_pw = "UltraSecretPassword!2027"
    masked_pw = doctor.mask_secret(raw_pw)
    assert raw_pw not in masked_pw
    assert "UltraSecret" not in masked_pw
    assert masked_pw == f"설정됨(길이 {len(raw_pw)})"

    raw_uri = f"postgresql://llm_student:{raw_pw}@127.0.0.1:15432/tossbank_llm"
    masked_uri = doctor.mask_postgres_uri(raw_uri)
    assert raw_pw not in masked_uri
    assert "llm_student:****@127.0.0.1:15432/tossbank_llm" in masked_uri

    assert doctor.is_placeholder_secret("sk-proj-replace-with-your-openai-api-key") is True
    assert doctor.is_placeholder_secret("sk-proj-your-key-here") is True
    assert doctor.is_placeholder_secret(raw_openai) is False


@pytest.mark.parametrize("stage", ["all", "day1", "unit02", "unit08", "unit09", "unit10", "unit12", "appendix"])
def test_run_doctor_all_stages_offline_return_structured_report(stage: str) -> None:
    doctor = _load_doctor_module()
    report = doctor.run_doctor(stage=stage, offline=True, project_root=PROJECT_ROOT)

    assert report["read_only"] is True
    assert report["stage"] == stage
    assert report["offline"] is True
    assert isinstance(report["checks"], list) and len(report["checks"]) >= 1
    assert report["summary"]["total"] == len(report["checks"])
    assert sum(report["summary"][k] for k in ("ok", "warn", "fail", "info")) == report["summary"]["total"]

    for chk in report["checks"]:
        assert set(chk.keys()) >= {"stage", "check_id", "title", "status", "detail", "fix_unix", "fix_windows"}
        assert chk["status"] in {"OK", "WARN", "FAIL", "INFO"}

    rendered = doctor.format_report_text(report)
    assert "읽기 전용" in rendered


def test_doctor_secret_masking_and_readonly_on_temp_workspace(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    doctor = _load_doctor_module()

    secret_openai = "sk-proj-RealLookingSecretToken987654321"
    secret_db_pw = "SuperSecretDbPass!99"
    secret_neo4j_pw = "CustomNeo4jSecret!77"
    secret_deploy_pw = "DeployProdSecret!88"
    secret_deploy_openai = "sk-proj-DeployOpenAiSecret1122334455"

    (tmp_path / ".env").write_text(
        "\n".join(
            [
                f'OPENAI_API_KEY="{secret_openai}"',
                f'COURSE_POSTGRES_URI="postgresql://llm_student:{secret_db_pw}@127.0.0.1:15432/tossbank_llm"',
                f'NEO4J_PASSWORD="{secret_neo4j_pw}"',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    deploy_dir = tmp_path / "deploy" / "unit-10"
    deploy_dir.mkdir(parents=True)
    (deploy_dir / ".env").write_text(
        "\n".join(
            [
                "POSTGRES_USER=llm_student",
                f"POSTGRES_PASSWORD={secret_deploy_pw}",
                "POSTGRES_DB=tossbank_llm",
                f"OPENAI_API_KEY={secret_deploy_openai}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("COURSE_POSTGRES_URI", raising=False)
    monkeypatch.delenv("NEO4J_PASSWORD", raising=False)

    before_files = sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*"))
    before_env = dict(os.environ)

    report = doctor.run_doctor(stage="all", offline=True, project_root=tmp_path)
    serialized = json.dumps(report, ensure_ascii=False)
    rendered = doctor.format_report_text(report)

    # 1. 실제 시크릿 원문은 JSON 및 텍스트 출력 어디에도 절대 포함되지 않아야 한다.
    for secret in (secret_openai, secret_db_pw, secret_neo4j_pw, secret_deploy_pw, secret_deploy_openai):
        assert secret not in serialized
        assert secret not in rendered

    # 2. 100% 읽기 전용: 파일 추가/수정 없음 & os.environ 변경 없음
    after_files = sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*"))
    assert before_files == after_files
    assert dict(os.environ) == before_env

    # 3. NEO4J_PASSWORD 불일치 경고 확인
    neo4j_chk = next(c for c in report["checks"] if c["check_id"] == "appendix.neo4j_password")
    assert neo4j_chk["status"] == "WARN"
    assert neo4j_chk["meta"]["matches_course_default"] is False


def test_doctor_placeholder_key_and_matching_neo4j_password(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    doctor = _load_doctor_module()

    (tmp_path / ".env").write_text(
        'OPENAI_API_KEY="sk-proj-replace-with-your-openai-api-key"\nNEO4J_PASSWORD="llm_graph_2027"\n',
        encoding="utf-8",
    )
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("NEO4J_PASSWORD", raising=False)

    unit02 = doctor.run_doctor(stage="unit02", offline=True, project_root=tmp_path)
    key_chk = next(c for c in unit02["checks"] if c["check_id"] == "unit02.openai_key")
    assert key_chk["status"] == "WARN"
    assert "Unit 01" in key_chk["detail"]
    assert key_chk["fix_unix"] and key_chk["fix_windows"]

    appendix = doctor.run_doctor(stage="appendix", offline=True, project_root=tmp_path)
    neo4j_chk = next(c for c in appendix["checks"] if c["check_id"] == "appendix.neo4j_password")
    assert neo4j_chk["status"] == "OK"
    assert neo4j_chk["meta"]["matches_course_default"] is True


def test_doctor_cli_json_and_text_offline_subprocess() -> None:
    proc_json = subprocess.run(
        [sys.executable, str(DOCTOR_SCRIPT), "--stage", "all", "--json", "--offline"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert proc_json.returncode == 0, proc_json.stderr
    payload = json.loads(proc_json.stdout)
    assert payload["read_only"] is True
    assert payload["stages_run"] == ["day1", "unit02", "unit08", "unit09", "unit10", "unit12", "appendix"]
    assert payload["summary"]["total"] >= 14

    proc_text = subprocess.run(
        [sys.executable, str(DOCTOR_SCRIPT), "--stage", "day1", "--offline"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert proc_text.returncode == 0, proc_text.stderr
    assert "[DAY1]" in proc_text.stdout


def test_setup_korean_matplotlib_export_and_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    import matplotlib
    from matplotlib import font_manager
    import langchain_lecture
    from langchain_lecture import setup_korean_matplotlib
    from langchain_lecture.nb_helpers import setup_korean_matplotlib as direct_helper

    assert "setup_korean_matplotlib" in langchain_lecture.__all__
    assert setup_korean_matplotlib is direct_helper

    selected = setup_korean_matplotlib(quiet=True)
    assert isinstance(selected, str) and len(selected) > 0
    assert matplotlib.rcParams["axes.unicode_minus"] is False

    # 한글 폰트가 전혀 없는 환경에서도 예외 없이 안전하게 폴백해야 한다.
    monkeypatch.setattr(font_manager.fontManager, "ttflist", [])
    fallback = setup_korean_matplotlib(quiet=True)
    assert isinstance(fallback, str) and len(fallback) > 0
    assert matplotlib.rcParams["axes.unicode_minus"] is False


def test_daypilot_ports_and_cors_allow_compose_coexistence() -> None:
    from daypilot.api.app import app

    compose_text = (PROJECT_ROOT / "apps" / "daypilot" / "docker-compose.yml").read_text(encoding="utf-8")
    assert '"127.0.0.1:15434:5432"' in compose_text
    assert '"8020:8000"' in compose_text
    assert "VITE_API_BASE_URL: http://localhost:8020" in compose_text
    assert "postgres:5432" in compose_text

    cors_mw = next(mw for mw in app.user_middleware if mw.cls.__name__ == "CORSMiddleware")
    origins = set(cors_mw.kwargs.get("allow_origins", ()))
    assert {
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8020",
        "http://127.0.0.1:8020",
    } <= origins

