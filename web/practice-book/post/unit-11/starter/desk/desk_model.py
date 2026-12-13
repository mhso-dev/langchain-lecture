"""Unit 11 별책 미션 · 평가 대상의 실제 모델 연결과 사용량 계측 (제공 파일 — 고치지 않습니다. Unit 07과 같은 파일에 model_name 인자만 더함)

이 미션의 에이전트는 **실제 OpenAI 모델**을 부릅니다. 질문을 읽고 어떤 도구를 어떤 인자로 부를지, 마지막에 뭐라고 답할지는
모두 모델이 그때그때 정합니다. 그래서 같은 질문에도 문장과 도구 호출 순서가 실행마다 조금씩 다를 수 있습니다.

- API 키가 꼭 필요합니다. 저장소 루트의 .env 파일에 OPENAI_API_KEY를 적어 두세요(.env.example 참고).
  키가 없으면 require_api_key()가 바로 멈춥니다. 키 없이 도는 대체 모델은 없습니다.
- 모델 이름은 MODEL_NAME 한 곳에서 정합니다(기본 gpt-6-luna). 바꾸려면 환경변수 PRACTICE_OPENAI_MODEL을 쓰세요.
- 토큰 수와 지연 시간은 UsageMeter가 **실제 응답에서 읽고 실제로 잰 값**입니다. 금액은 계산하지 않습니다.
  단가는 모델과 시기에 따라 바뀌므로, 필요하면 OpenAI 가격표의 그날 단가를 토큰 수에 직접 곱하세요.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_openai import ChatOpenAI

MODEL_NAME = os.environ.get("PRACTICE_OPENAI_MODEL", "gpt-6-luna")
KEY_HELP = ("OPENAI_API_KEY가 없습니다. 이 미션은 실제 OpenAI 모델을 부릅니다. 저장소 루트의 .env 파일에 "
            "OPENAI_API_KEY=... 한 줄을 넣거나 환경변수로 넘긴 뒤 다시 실행하세요.")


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

    calls 한 줄: {"model", "input_tokens", "output_tokens", "latency_ms"}
    """

    def __init__(self) -> None:
        self.calls: list[dict] = []
        self._started: dict[Any, float] = {}

    def on_chat_model_start(self, serialized: Any, messages: Any, *, run_id: Any, **kwargs: Any) -> None:
        self._started[run_id] = time.perf_counter()

    def on_llm_end(self, response: Any, *, run_id: Any, **kwargs: Any) -> None:
        elapsed_ms = int(round((time.perf_counter() - self._started.pop(run_id, time.perf_counter())) * 1000))
        message = response.generations[0][0].message
        usage = getattr(message, "usage_metadata", None) or {}
        self.calls.append({"model": (message.response_metadata or {}).get("model_name", MODEL_NAME),
                           "input_tokens": int(usage.get("input_tokens", 0)), "output_tokens": int(usage.get("output_tokens", 0)),
                           "latency_ms": elapsed_ms})

    def on_llm_error(self, error: BaseException, *, run_id: Any, **kwargs: Any) -> None:
        self._started.pop(run_id, None)

    def mark(self) -> int:
        """지금까지의 호출 수. since(mark)로 '이 시점 이후'의 사용량만 볼 때 씁니다."""
        return len(self.calls)

    def since(self, mark: int = 0) -> dict:
        rows = self.calls[mark:]
        return {"model": rows[-1]["model"] if rows else MODEL_NAME, "model_calls": len(rows),
                "input_tokens": sum(r["input_tokens"] for r in rows), "output_tokens": sum(r["output_tokens"] for r in rows),
                "latency_ms": sum(r["latency_ms"] for r in rows)}

    def line(self, mark: int = 0) -> str:
        u = self.since(mark)
        return (f"모델 {u['model']} · 호출 {u['model_calls']}회 · 입력 {u['input_tokens']:,} / 출력 {u['output_tokens']:,} 토큰 · "
                f"모델 응답 대기 {u['latency_ms'] / 1000:.1f}초(실측)")


class _OneToolAtATime(ChatOpenAI):
    """도구를 한 번에 하나씩만 부르게 합니다. 심사 결과를 보기 전에 기록 도구를 같이 부르는 일을 막습니다."""

    def bind_tools(self, tools: Any, **kwargs: Any) -> Any:
        kwargs.setdefault("parallel_tool_calls", False)
        return super().bind_tools(tools, **kwargs)


def _make(meter: UsageMeter | None, model_name: str | None = None) -> ChatOpenAI:
    require_api_key()
    name = model_name or MODEL_NAME
    if name.startswith("gpt-6.2-sol"):
        return _OneToolAtATime(model=name, reasoning_effort="low", use_responses_api=True,
                               timeout=60, max_retries=2, callbacks=[meter] if meter else None)
    return _OneToolAtATime(model=name, reasoning_effort="none", temperature=0,
                           timeout=60, max_retries=2, callbacks=[meter] if meter else None)


def make_desk_model(meter: UsageMeter | None = None, model_name: str | None = None) -> ChatOpenAI:
    """데스크 에이전트가 쓰는 실제 모델. meter를 넘기면 호출마다 토큰과 지연이 쌓입니다."""
    return _make(meter, model_name)


def make_log_analyst_model(meter: UsageMeter | None = None, model_name: str | None = None) -> ChatOpenAI:
    """로그 분석 서브에이전트가 쓰는 실제 모델(같은 모델, 다른 대화)."""
    return _make(meter, model_name)
