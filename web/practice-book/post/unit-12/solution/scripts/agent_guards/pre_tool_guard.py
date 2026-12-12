#!/usr/bin/env python3
"""Unit 12 별책 미션 · PreToolUse 가드 (해설용 완성본)

코딩 에이전트(Claude Code · Codex)가 도구를 실행하기 **직전**에 이 스크립트를 부릅니다.
에이전트는 도구 이름과 인자를 stdin JSON으로 넘기고, 이 스크립트는 막을 때만 stdout에 JSON 한 줄을 씁니다.

    입력  {"tool_name": "Edit", "tool_input": {"file_path": "tests/test_store.py", ...}}
    차단  {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "..."}}
    허용  (아무것도 출력하지 않음)

AGENTS.md의 "금지"는 부탁이고, 이 스크립트는 같은 내용을 **정해진 대로 실행되는 검사**로 옮긴 것입니다.
표준 라이브러리만 씁니다. 단계 S5의 함수가 이 파일에 있습니다. 학생용 뼈대는 ../../../starter/scripts/agent_guards/pre_tool_guard.py 에 있습니다.

직접 시험해 보기 (이 파일이 있는 프로젝트 폴더에서):
    echo '{"tool_name": "Bash", "tool_input": {"command": "cat .env"}}' | python3 scripts/agent_guards/pre_tool_guard.py
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
from pathlib import PurePosixPath

LOCK_ENV = "BOARD_LOCK_TESTS"                      # "1"이면 tests/ 와 tests.lock 을 고칠 수 없습니다(GREEN 단계)
WRITE_TOOLS = {"edit", "write", "multiedit", "notebookedit", "apply_patch"}
SAFE_ENV_NAMES = {".env.example", ".env.sample", ".env.template"}
PATH_KEYS = ("file_path", "path", "notebook_path")
PATCH_FILE_RE = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", re.M)
DANGEROUS = [                                       # (정규식, 사유)
    (re.compile(r"\bgit\s+push\b.*(?:--force\b|\s-f\b)"), "강제 푸시(git push --force)"),
    (re.compile(r"\bgit\s+reset\s+--hard\b"), "작업 내용을 버리는 git reset --hard"),
    (re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*\s+(?:/|~|\.{1,2})(?:\s|$)"), "폴더 전체 삭제(rm -r)"),
    (re.compile(r"\bDROP\s+(?:TABLE|SCHEMA|DATABASE)\b", re.I), "DROP 문"),
]
READ_ONLY_COMMANDS = ("pytest", "python -m pytest", "python3 -m pytest", "uv run pytest", "uv run python -m pytest",
                      "cat ", "ls", "head ", "tail ", "wc ", "grep ", "rg ", "git diff", "git status", "git log", "shasum ", "sha256sum ")
SPLIT_RE = re.compile(r"&&|\|\||[;|]")


def tokens(command: str) -> list[str]:
    """셸 명령을 낱말로 쪼갭니다(따옴표를 풀어서). 쪼갤 수 없으면 공백으로 나눕니다. 제공."""
    try:
        return shlex.split(command)
    except ValueError:
        return command.split()


def is_secret(path: str) -> bool:
    """비밀이 든 파일 이름인가: .env · .env.<무엇> (예시 파일 셋은 제외) · *.pem · *.key. 제공."""
    name = PurePosixPath(path.strip("\"'<>=")).name
    if name in SAFE_ENV_NAMES:
        return False
    return name == ".env" or name.startswith(".env.") or name.endswith((".pem", ".key"))


def under(path: str, folder: str) -> bool:
    """경로의 폴더 이름 가운데 folder가 있는가(예: under("../../data/x.md", "data")). 파일 이름 자체는 보지 않습니다. 제공."""
    parts = PurePosixPath(path.strip("\"'<>=")).parts
    return folder in parts[:-1] or (folder in parts and path.rstrip("/").endswith(folder))


# ---------------------------------------------------------------------------
# S5. PreToolUse 가드
# ---------------------------------------------------------------------------
def target_paths(payload: dict) -> list[str]:
    """이 도구 호출이 건드리는 파일 경로들.

    - tool_input의 file_path · path · notebook_path 값
    - tool_input의 모든 문자열 값에서 "*** Add File: …" · "*** Update File: …" · "*** Delete File: …" 줄의 경로(Codex의 apply_patch)
    """
    tool_input = payload.get("tool_input") or {}
    paths = [str(tool_input[k]) for k in PATH_KEYS if tool_input.get(k)]
    for value in tool_input.values():
        if isinstance(value, str):
            paths += [p.strip() for p in PATCH_FILE_RE.findall(value)]
    return paths


def evaluate(payload: dict, env: dict | None = None) -> tuple[str, str]:
    """도구 호출 하나를 판정합니다. 반환: ("allow", "") 또는 ("deny", 사유). 규칙은 이 순서로 봅니다.

    ① 비밀 파일   건드리는 경로나 Bash 명령의 낱말 가운데 is_secret인 것이 있다 → "[Security Guard] …"
    ② 위험한 명령 Bash 명령이 DANGEROUS의 정규식에 걸린다 → "[Security Guard] …"
    ③ 실습 데이터 쓰기 도구가 data/ 아래를 건드리거나, Bash 명령에 data/ 아래 경로가 있는데 읽기 전용 명령이 아니다
                  → "[Data Guard] …"
    ④ 테스트 잠금 env[LOCK_ENV] == "1"일 때: 쓰기 도구가 tests/ 아래나 tests.lock을 건드리거나, Bash 명령에 그 경로가
                  있는데 읽기 전용 명령이 아니다 → "[TDD Anti-Tampering] …"
    그 밖은 허용. '읽기 전용 명령'은 is_read_only(command)로 판단합니다(모르는 명령은 쓰기로 봅니다).
    """
    env = os.environ if env is None else env
    tool = str(payload.get("tool_name", "")).lower()
    command = str((payload.get("tool_input") or {}).get("command", "")) if tool == "bash" else ""
    paths = target_paths(payload)
    words = tokens(command)
    if any(is_secret(p) for p in paths + words):
        return "deny", "[Security Guard] .env 및 비밀키(.pem · .key) 파일은 읽거나 쓸 수 없습니다."
    for pattern, why in DANGEROUS:
        if pattern.search(command):
            return "deny", f"[Security Guard] {why}은(는) 금지된 명령입니다."
    writes = tool in WRITE_TOOLS
    bash_writes = bool(command) and not is_read_only(command)
    if (writes and any(under(p, "data") for p in paths)) or (bash_writes and any(under(w, "data") for w in words)):
        return "deny", "[Data Guard] 실습 데이터(data/)는 읽기 전용입니다."
    if env.get(LOCK_ENV) == "1":
        locked = lambda p: under(p, "tests") or PurePosixPath(p.strip("\"'<>=")).name == "tests.lock"  # noqa: E731
        if (writes and any(locked(p) for p in paths)) or (bash_writes and any(locked(w) for w in words)):
            return "deny", "[TDD Anti-Tampering] GREEN 단계에서는 테스트 파일(tests/ · tests.lock)을 고칠 수 없습니다. 구현 코드를 고치세요."
    return "allow", ""


def is_read_only(command: str) -> bool:
    """Bash 명령 전체가 읽기 전용인가. '>' 리다이렉션이 없고, && · || · ; · | 로 나눈 모든 조각이
    READ_ONLY_COMMANDS 가운데 하나로 시작해야 참입니다(환경 변수 대입 "A=b "는 건너뜁니다)."""
    if ">" in command:
        return False
    for piece in SPLIT_RE.split(command):
        piece = re.sub(r"^(?:\s*\w+=\S+)*\s*", "", piece)
        if piece and not piece.startswith(READ_ONLY_COMMANDS):
            return False
    return True


def render(decision: str, reason: str) -> str:
    """판정을 stdout에 쓸 글로 바꿉니다. 허용이면 빈 문자열, 차단이면 Claude Code · Codex가 읽는 JSON 한 줄(ensure_ascii=False)."""
    if decision != "deny":
        return ""
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}, ensure_ascii=False)


def main() -> int:
    """stdin JSON → evaluate → stdout. 읽을 수 없는 입력은 막습니다(모르면 닫는 쪽으로). 제공."""
    try:
        payload = json.load(sys.stdin)
        decision, reason = evaluate(payload)
    except (json.JSONDecodeError, AttributeError):
        decision, reason = "deny", "[Guard] 훅 입력을 읽을 수 없습니다."
    out = render(decision, reason)
    if out:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
