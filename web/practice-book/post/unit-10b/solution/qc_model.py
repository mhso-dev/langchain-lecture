"""Unit 10B 별책 미션 · 실제 모델 연결과 사용량 계측 (제공 파일 — 고치지 않아도 됩니다)

이 미션의 하네스는 **실제 OpenAI 모델** 두 개를 씁니다.

    주 에이전트   make_qc_model()    스킬 문서를 읽고, 도구를 어떤 순서로 부를지 정하고, 검수 보고서를 직접 씁니다.
    서브에이전트  make_pii_model()   pii-reviewer. scan_contacts 결과를 읽고 큐 번호와 종류만 한 문단으로 보고합니다.

- API 키가 꼭 필요합니다. 저장소 루트의 .env 파일에 OPENAI_API_KEY를 적어 두세요(.env.example 참고).
  키가 없으면 require_api_key()가 바로 멈춥니다. 키 없이 도는 대체 모델은 없습니다.
- 모델 이름은 환경변수 PRACTICE_OPENAI_MODEL(주) · PRACTICE_OPENAI_SUB_MODEL(서브)로 바꿉니다. 기본은 둘 다 gpt-6-luna입니다.
- 토큰 수와 지연 시간은 **실제 응답에서 읽고 실제로 잰 값**입니다. 금액은 계산하지 않습니다.
  단가는 모델과 시기에 따라 바뀌므로, 필요하면 OpenAI 가격표의 그날 단가를 토큰 수에 직접 곱하세요.
- 모델이 쓰는 보고서 문장과 도구 호출 순서는 실행마다 조금씩 다를 수 있습니다.
  그래서 검사는 문장이 아니라 파일·승인 대기·권한 거부처럼 하네스가 보장하는 결과를 봅니다.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_openai import ChatOpenAI

MODEL_NAME = os.environ.get("PRACTICE_OPENAI_MODEL", "gpt-6-luna")
SUB_MODEL_NAME = os.environ.get("PRACTICE_OPENAI_SUB_MODEL", MODEL_NAME)
KEY_HELP = ("OPENAI_API_KEY가 없습니다. 이 미션은 실제 OpenAI 모델을 부릅니다. 저장소 루트의 .env 파일에 "
            "OPENAI_API_KEY=... 한 줄을 넣거나 환경변수로 넘긴 뒤 다시 실행하세요.")

# 화면에 쓰는 한글 이름(모델과 무관한 표기용 표)
RULE_TEXT = {"LEN": "한 줄 18자 초과", "LINES": "3줄 이상", "DUR_MIN": "노출 1초 미만", "DUR_MAX": "노출 7초 초과", "OVERLAP": "시간 겹침",
             "FILLER": "군말", "SPEAKER": "화자 비어 있음", "PII": "연락처 노출"}
SEVERITY_TEXT = {"block": "차단", "fix": "수정", "advice": "권고"}
VERDICT_TEXT = {"block": "공개 불가(차단 규칙 위반)", "fix": "수정 후 재검수", "pass": "공개 가능"}


def _key_from_dotenv() -> str:
    """지금 폴더에서 위로 올라가며 처음 만나는 .env에서 OPENAI_API_KEY 한 값만 읽습니다(다른 값은 건드리지 않습니다)."""
    from dotenv import dotenv_values

    for folder in (Path.cwd(), *Path.cwd().parents):
        env_file = folder / ".env"
        if env_file.is_file():
            return str(dotenv_values(env_file).get("OPENAI_API_KEY") or "")
    return ""


def require_api_key() -> None:
    """키가 환경변수에 없으면 .env에서 찾아 넣습니다. 그래도 없으면 RuntimeError로 멈춥니다. 키 값은 어디에도 출력하지 않습니다."""
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        found = _key_from_dotenv().strip()
        if found:
            os.environ["OPENAI_API_KEY"] = found
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        raise RuntimeError(KEY_HELP)


class UsageMeter(BaseCallbackHandler):
    """모델 호출마다 실제 사용량을 적습니다: 입력·출력 토큰(응답의 usage 값), 지연(호출 시작부터 응답까지 실제로 잰 시간).

    calls 한 줄: {"role": "main" | "pii", "model", "input_tokens", "output_tokens", "latency_ms"}
    주 에이전트와 서브에이전트가 같은 계측기를 쓰되 role로 구분합니다.
    """

    def __init__(self) -> None:
        self.calls: list[dict] = []
        self._started: dict[Any, tuple[float, str]] = {}

    def on_chat_model_start(self, serialized: Any, messages: Any, *, run_id: Any, tags: Any = None, **kwargs: Any) -> None:
        self._started[run_id] = (time.perf_counter(), "pii" if "role:pii" in (tags or []) else "main")

    def on_llm_end(self, response: Any, *, run_id: Any, **kwargs: Any) -> None:
        started, role = self._started.pop(run_id, (time.perf_counter(), "main"))
        message = response.generations[0][0].message
        usage = getattr(message, "usage_metadata", None) or {}
        self.calls.append({"role": role, "model": (message.response_metadata or {}).get("model_name", MODEL_NAME),
                           "input_tokens": int(usage.get("input_tokens", 0)), "output_tokens": int(usage.get("output_tokens", 0)),
                           "latency_ms": int(round((time.perf_counter() - started) * 1000))})

    def on_llm_error(self, error: BaseException, *, run_id: Any, **kwargs: Any) -> None:
        self._started.pop(run_id, None)

    def mark(self) -> int:
        """지금까지의 호출 수. since(mark)로 '이 시점 이후'의 사용량만 볼 때 씁니다."""
        return len(self.calls)

    def since(self, mark: int = 0) -> dict:
        rows = self.calls[mark:]
        return {"model": rows[-1]["model"] if rows else MODEL_NAME, "model_calls": len(rows),
                "main_calls": sum(1 for r in rows if r["role"] == "main"), "pii_calls": sum(1 for r in rows if r["role"] == "pii"),
                "input_tokens": sum(r["input_tokens"] for r in rows), "output_tokens": sum(r["output_tokens"] for r in rows),
                "latency_ms": sum(r["latency_ms"] for r in rows)}

    def line(self, mark: int = 0) -> str:
        u = self.since(mark)
        return (f"모델 {u['model']} · 호출 {u['model_calls']}회(주 {u['main_calls']} · 서브 {u['pii_calls']}) · "
                f"입력 {u['input_tokens']:,} / 출력 {u['output_tokens']:,} 토큰 · 모델 응답 대기 {u['latency_ms'] / 1000:.1f}초(실측)")


class _OneToolAtATime(ChatOpenAI):
    """도구를 한 번에 하나씩만 부르게 합니다. 검사 결과를 보기 전에 보고서·수정본 도구를 같이 부르는 일을 막습니다."""

    def bind_tools(self, tools: Any, **kwargs: Any) -> Any:
        kwargs.setdefault("parallel_tool_calls", False)
        return super().bind_tools(tools, **kwargs)


def _make(name: str, meter: UsageMeter | None, *, tags: list[str] | None = None) -> ChatOpenAI:
    require_api_key()
    options = {"timeout": 90, "max_retries": 2, "callbacks": [meter] if meter else None, "tags": tags}
    if name.startswith("gpt-6.2-sol"):
        return _OneToolAtATime(model=name, reasoning_effort="low", use_responses_api=True, **options)
    return _OneToolAtATime(model=name, reasoning_effort="none", temperature=0, **options)


def make_qc_model(meter: UsageMeter | None = None) -> ChatOpenAI:
    """주 에이전트의 실제 모델. Luna는 추론을 끄고 temperature=0으로 실행합니다."""
    return _make(MODEL_NAME, meter)


def make_pii_model(meter: UsageMeter | None = None) -> ChatOpenAI:
    """pii-reviewer 서브에이전트의 실제 모델. 계측기에는 role=pii로 따로 적힙니다."""
    return _make(SUB_MODEL_NAME, meter, tags=["role:pii"])
