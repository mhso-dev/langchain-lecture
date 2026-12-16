#!/usr/bin/env python3
"""DayPilot PreToolUse Guard — Claude Code, OpenAI Codex, Google Antigravity 트리플 어댑터."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Literal

Platform = Literal["agy", "codex", "claude"]

AGY_PAYLOAD_KEYS = {
    "toolCall",
    "continuationActive",
    "executionNum",
    "terminationReason",
    "fullyIdle",
    "conversationId",
    "workspacePaths",
    "hookEventName",
    "stepIdx",
}

# 파일 쓰기 도구명(소문자 비교). 훅 matcher(.claude/settings.json · .codex/hooks.json · .agents/hooks.json)에
# 쓰기 도구를 추가하면 반드시 여기에도 등록한다 — 한쪽만 고치면 GREEN 단계 테스트 잠금이 그 도구에서 뚫린다.
WRITE_TOOLS = {
    # Claude Code · OpenAI Codex
    "write",
    "edit",
    "multiedit",
    "notebookedit",
    "apply_patch",
    # Google Antigravity
    "write_to_file",
    "write_file",
    "edit_file",
    "replace_file_content",
    "multi_replace_file_content",
}
SHELL_TOOLS = {"bash", "run_command", "shell", "exec_command"}
# 읽기 전용 도구명. 테스트 잠금 중에는 여기에 없는 도구를 모두 '쓰기 가능'으로 간주한다(이름을 모르는 도구는 기본 차단).
READ_TOOLS = {"read", "view_file", "read_file", "grep", "glob", "grep_search", "find_by_name"}

SECRET_FILE_RE = re.compile(
    r"(^|[\s/\\=:'\"])(\.env(\.[a-zA-Z0-9_-]+)?|secrets\.[a-zA-Z0-9_-]+|[a-zA-Z0-9_.-]+\.(pem|key))($|[\s'\":;])",
    re.IGNORECASE,
)
SAFE_ENV_TEMPLATE_RE = re.compile(r"\.env\.(example|sample|template)\b", re.IGNORECASE)

DESTRUCTIVE_CMD_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    # 옵션 위치가 뒤에 와도(git push origin main --force) 잡도록 같은 명령 구간 안의 --force / -f 를 찾는다.
    (re.compile(r"\bgit\s+push\b[^;&|\n]*?\s(--force|-f)\b", re.IGNORECASE), "강제 푸시(git push --force)"),
    (
        re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+/(\s|$|\*)", re.IGNORECASE),
        "루트 디렉터리 삭제(rm -rf /)",
    ),
    (re.compile(r"\bDROP\s+SCHEMA\b", re.IGNORECASE), "스키마 삭제(DROP SCHEMA)"),
    (re.compile(r"\bTRUNCATE\s+TABLE\b", re.IGNORECASE), "테이블 절단(TRUNCATE TABLE)"),
]

TEST_PATH_RE = re.compile(
    r"(^|[\s'\"/\\=:(])(tests(/|\\)|test_[^/\\\s'\")]+\.py|[^/\\\s'\"]+_test\.py|[^/\\\s'\"]+\.test\.[jt]sx?)",
    re.IGNORECASE,
)
SHELL_WRITE_TEST_RE = re.compile(
    r"(>|>>|\bsed\s+-i|\bperl\s+-[a-zA-Z]*i|\btee\b|\brm\b|\bmv\b|\bcp\b|\btouch\b|\btruncate\b|\bdd\b)"
    r".*?(tests(/|\\)|test_[^/\\\s'\")]+\.py|[^/\\\s'\"]+_test\.py|[^/\\\s'\"]+\.test\.[jt]sx?)",
    re.IGNORECASE | re.DOTALL,
)
INLINE_EXEC_RE = re.compile(
    r"(\b(?:uv\s+run\s+)?python\d*(?:\.\d+)?\s+(?:-[a-zA-Z0-9]+\s+)*-c\b"
    r"|\bnode\s+(?:--?[a-zA-Z0-9_-]+\s+)*(-e|--eval)\b"
    r"|\bperl\s+(?:-[a-zA-Z0-9]+\s+)*-[a-zA-Z]*e\b"
    r"|\bruby\s+(?:-[a-zA-Z0-9]+\s+)*-[a-zA-Z]*e\b"
    r"|\b(?:sh|bash|zsh)\s+(?:-[a-zA-Z]+\s+)*-[a-zA-Z]*c\b)",
    re.IGNORECASE,
)
WRITE_API_RE = re.compile(
    r"(\bwrite_text\b|\bwrite_bytes\b|\bopen\s*\(|\bunlink\b|\brmtree\b|\btruncate\b"
    r"|\bos\.remove\b|\bos\.rename\b|\bos\.replace\b|\bshutil\.)",
    re.IGNORECASE,
)


def detect_agent_platform(payload: dict[str, Any]) -> Platform:
    """입력 JSON 페이로드 구조로 3대 코딩 에이전트 플랫폼을 판별한다."""
    if (
        any(key in payload for key in AGY_PAYLOAD_KEYS)
        or payload.get("client") == "agy"
        or payload.get("agentPlatform") == "agy"
    ):
        return "agy"
    if payload.get("client") == "codex" or ("hook_event_name" in payload and "turn_id" in payload):
        return "codex"
    return "claude"


def _collect_strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        items: list[str] = []
        for v in value.values():
            items.extend(_collect_strings(v))
        return items
    if isinstance(value, list):
        items = []
        for v in value:
            items.extend(_collect_strings(v))
        return items
    return []


def extract_tool_context(payload: dict[str, Any]) -> tuple[str, dict[str, Any], list[str]]:
    """플랫폼별 페이로드에서 도구 이름, 인자 딕셔너리, 문자열 목록을 정규화해 추출한다."""
    if "toolCall" in payload and isinstance(payload["toolCall"], dict):
        tc = payload["toolCall"]
        tool_name = str(tc.get("name") or tc.get("toolName") or "")
        raw_args = (
            tc["args"]
            if "args" in tc and tc["args"] is not None
            else (tc.get("arguments") or tc.get("parameters") or tc.get("input") or {})
        )
        if isinstance(raw_args, str):
            try:
                raw_args = json.loads(raw_args)
            except json.JSONDecodeError:
                raw_args = {"raw": raw_args}
        elif not isinstance(raw_args, dict) and isinstance(tc.get("argumentsJson"), str):
            try:
                raw_args = json.loads(tc["argumentsJson"])
            except json.JSONDecodeError:
                raw_args = {"raw": tc["argumentsJson"]}
        args = raw_args if isinstance(raw_args, dict) else {"value": raw_args}
        return tool_name, args, _collect_strings(args)

    tool_name = str(payload.get("tool_name") or payload.get("toolName") or "")
    raw_input = payload.get("tool_input") or payload.get("toolInput") or {}
    if isinstance(raw_input, str):
        args = {"input": raw_input}
    elif isinstance(raw_input, dict):
        args = raw_input
    else:
        args = {}
    return tool_name, args, _collect_strings(args)


def _contains_secret_target(text: str) -> bool:
    scrubbed = SAFE_ENV_TEMPLATE_RE.sub("", text)
    return bool(SECRET_FILE_RE.search(scrubbed))


def evaluate_guard_rules(payload: dict[str, Any], env: dict[str, str] | None = None) -> str | None:
    """위반 사유가 있으면 차단 메시지 문자열을, 안전하면 None을 반환한다."""
    runtime_env = env if env is not None else dict(os.environ)
    tool_name, args, all_texts = extract_tool_context(payload)
    lower_tool = tool_name.lower()
    joined_text = "\n".join(all_texts)

    # 규칙 1: .env 및 비밀 키 파일 열람 / 셸 유출 차단
    for candidate in all_texts:
        if _contains_secret_target(candidate):
            return "[Security Guard] .env 및 비밀키(.pem, .key, secrets.*) 파일 접근·출력은 금지됩니다."

    # 규칙 2: 파괴적 명령 차단
    for pattern, label in DESTRUCTIVE_CMD_PATTERNS:
        if pattern.search(joined_text):
            return f"[Destructive Command Guard] 파괴적 명령({label}) 실행이 차단되었습니다."

    # 규칙 3: TDD GREEN 단계 테스트 변조 차단 (DAYPILOT_LOCK_TESTS=1)
    if runtime_env.get("DAYPILOT_LOCK_TESTS") == "1":
        # 등록된 쓰기 도구 + 읽기·셸 어디에도 없는 미등록 도구(기본 차단)가 테스트 경로를 건드리면 차단
        if lower_tool in WRITE_TOOLS or lower_tool not in (READ_TOOLS | SHELL_TOOLS):
            for candidate in all_texts:
                if TEST_PATH_RE.search(candidate):
                    return "[TDD Anti-Tampering] GREEN 구현 단계에서는 테스트 파일을 수정할 수 없습니다."
        if lower_tool in SHELL_TOOLS:
            raw_cmd = args.get("command") or args.get("CommandLine") or args.get("cmd")
            if isinstance(raw_cmd, list):
                cmd = " ".join(str(x) for x in raw_cmd)
            elif isinstance(raw_cmd, str) and raw_cmd:
                cmd = raw_cmd
            else:
                cmd = joined_text
            if SHELL_WRITE_TEST_RE.search(cmd):
                return "[TDD Anti-Tampering] GREEN 구현 단계에서는 테스트 파일을 수정할 수 없습니다."
            if TEST_PATH_RE.search(cmd) and (INLINE_EXEC_RE.search(cmd) or WRITE_API_RE.search(cmd)):
                return "[TDD Anti-Tampering] GREEN 구현 단계에서는 테스트 파일을 수정할 수 없습니다."

    return None


def emit_decision(platform: Platform, deny_reason: str | None) -> int:
    """플랫폼별 표준 JSON 응답을 출력하고 종료 코드를 반환한다."""
    if platform == "agy":
        if deny_reason:
            print(json.dumps({"decision": "deny", "reason": deny_reason}, ensure_ascii=False))
        else:
            print(json.dumps({"decision": "allow"}, ensure_ascii=False))
        return 0

    if deny_reason:
        output = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": deny_reason,
            }
        }
        print(json.dumps(output, ensure_ascii=False))
        print(deny_reason, file=sys.stderr)
        if os.environ.get("DAYPILOT_HOOK_EXIT2") == "1":
            return 2
        return 0

    output = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
        }
    }
    print(json.dumps(output, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DayPilot PreToolUse Guard")
    parser.add_argument("--platform", choices=["agy", "codex", "claude"], default=None)
    cli_args = parser.parse_args(argv)

    raw = sys.stdin.read().strip()
    payload: dict[str, Any] = {}
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                payload = parsed
        except json.JSONDecodeError:
            payload = {}

    platform: Platform = cli_args.platform or detect_agent_platform(payload)
    deny_reason = evaluate_guard_rules(payload)
    return emit_decision(platform, deny_reason)


if __name__ == "__main__":
    raise SystemExit(main())
