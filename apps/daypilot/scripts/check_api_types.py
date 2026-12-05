#!/usr/bin/env python3
"""DayPilot API 계약 동기화 검증기 (FastAPI Pydantic <-> TypeScript types/api.ts)."""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PY_SCHEMA = PROJECT_ROOT / "backend" / "src" / "daypilot" / "schemas" / "models.py"
DEFAULT_TS_TYPES = PROJECT_ROOT / "frontend" / "src" / "types" / "api.ts"

REQUIRED_ENUMS = ("TaskStatus", "TaskPriority", "ConfirmationStatus")
REQUIRED_MODELS = (
    "TaskRead",
    "TimeBlockRead",
    "ConfirmationRead",
    "GoalDecomposeResponse",
    "GoalDecomposeRequest",
    "TaskCreate",
    "TaskStatusUpdate",
    "TimeBlockCreate",
    "ConflictItem",
    "TimeBlockCheckResponse",
    "BulkClearRequest",
    "BulkClearResponse",
    "ConfirmationResolveRequest",
    "BriefingRequest",
)


def parse_python_contracts(py_path: Path) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """AST를 사용해 Python Enum 값 집합과 Pydantic BaseModel 필드 집합을 추출한다."""
    tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
    enums: dict[str, set[str]] = {}
    models: dict[str, set[str]] = {}

    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        base_names = {
            (b.id if isinstance(b, ast.Name) else b.attr if isinstance(b, ast.Attribute) else "")
            for b in node.bases
        }
        if base_names & {"StrEnum", "Enum"}:
            literals: set[str] = set()
            for stmt in node.body:
                if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
                    literals.add(stmt.value.value)
            enums[node.name] = literals
        elif "BaseModel" in base_names:
            fields: set[str] = set()
            for stmt in node.body:
                if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                    field_name = stmt.target.id
                    if not field_name.startswith("_") and field_name != "model_config":
                        fields.add(field_name)
            models[node.name] = fields

    return enums, models


def parse_typescript_contracts(ts_path: Path) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """TypeScript 파일에서 유니온 타입 리터럴과 export interface 필드명을 추출한다."""
    source = ts_path.read_text(encoding="utf-8")
    enums: dict[str, set[str]] = {}
    interfaces: dict[str, set[str]] = {}

    type_pattern = re.compile(r"export\s+type\s+(\w+)\s*=\s*([^;]+);", re.MULTILINE)
    for match in type_pattern.finditer(source):
        name, rhs = match.group(1), match.group(2)
        literals = set(re.findall(r"""['"]([^'"]+)['"]""", rhs))
        if literals:
            enums[name] = literals

    iface_pattern = re.compile(r"export\s+interface\s+(\w+)\s*\{([^}]*)\}", re.MULTILINE | re.DOTALL)
    prop_pattern = re.compile(r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\??\s*:", re.MULTILINE)
    for match in iface_pattern.finditer(source):
        name, body = match.group(1), match.group(2)
        clean_body = re.sub(r"//.*", "", body)
        props = {m.group(1) for m in prop_pattern.finditer(clean_body)}
        interfaces[name] = props

    return enums, interfaces


def verify_contracts(py_path: Path, ts_path: Path) -> list[str]:
    """불일치 오류 메시지 목록을 반환한다. 완벽히 일치하면 빈 리스트를 반환한다."""
    errors: list[str] = []
    if not py_path.exists():
        return [f"백엔드 스키마 파일을 찾을 수 없습니다: {py_path}"]
    if not ts_path.exists():
        return [f"프론트엔드 타입 파일을 찾을 수 없습니다: {ts_path}"]

    py_enums, py_models = parse_python_contracts(py_path)
    ts_enums, ts_ifaces = parse_typescript_contracts(ts_path)

    for enum_name in REQUIRED_ENUMS:
        if enum_name not in py_enums:
            errors.append(f"[Python 누락] Enum '{enum_name}' 정의가 없습니다.")
            continue
        if enum_name not in ts_enums:
            errors.append(f"[TypeScript 누락] type '{enum_name}' 정의가 없습니다.")
            continue
        if py_enums[enum_name] != ts_enums[enum_name]:
            errors.append(
                f"[Enum 불일치] {enum_name}: Python={sorted(py_enums[enum_name])} vs TS={sorted(ts_enums[enum_name])}"
            )

    for model_name in REQUIRED_MODELS:
        if model_name not in py_models:
            errors.append(f"[Python 누락] BaseModel '{model_name}' 정의가 없습니다.")
            continue
        if model_name not in ts_ifaces:
            errors.append(f"[TypeScript 누락] interface '{model_name}' 정의가 없습니다.")
            continue
        missing_in_ts = py_models[model_name] - ts_ifaces[model_name]
        extra_in_ts = ts_ifaces[model_name] - py_models[model_name]
        if missing_in_ts or extra_in_ts:
            errors.append(
                f"[필드 불일치] {model_name}: TS 누락={sorted(missing_in_ts)}, TS 여분={sorted(extra_in_ts)}"
            )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="DayPilot Pydantic <-> TypeScript 계약 동기화 검사기")
    parser.add_argument("--py-file", type=Path, default=DEFAULT_PY_SCHEMA)
    parser.add_argument("--ts-file", type=Path, default=DEFAULT_TS_TYPES)
    args = parser.parse_args()

    errors = verify_contracts(args.py_file, args.ts_file)
    if errors:
        print("[CONTRACT DRIFT DETECTED]", file=sys.stderr)
        for err in errors:
            print(f" - {err}", file=sys.stderr)
        return 1

    print(
        f"[OK] API contract check passed: {len(REQUIRED_ENUMS)} enums & {len(REQUIRED_MODELS)} models 100% synchronized."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
