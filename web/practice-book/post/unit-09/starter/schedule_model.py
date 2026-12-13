"""Unit 09 별책 미션 · 실제 모델 연결과 사용량 계측 (제공 파일 — 고치지 않아도 됩니다)

이 미션은 **실제 OpenAI API**를 두 군데에서 부릅니다.

    채팅 모델   make_schedule_model()   변경 요청을 읽고 어떤 도구를 어떤 순서로 부를지, 마지막에 뭐라고 답할지 정합니다.
    임베딩 모델  embed_texts()           규정 조문과 질문을 256차원 벡터로 바꿉니다(pgvector 검색용).

- API 키가 꼭 필요합니다. 저장소 루트의 .env 파일에 OPENAI_API_KEY를 적어 두세요(.env.example 참고).
  키가 없으면 require_api_key()가 바로 멈춥니다. 키 없이 도는 대체 모델은 없습니다.
- 모델 이름은 MODEL_NAME · EMBED_MODEL 두 곳에서 정합니다. 환경변수 PRACTICE_OPENAI_MODEL · PRACTICE_OPENAI_EMBED_MODEL로 바꿉니다.
- 토큰 수와 지연 시간은 **실제 응답에서 읽고 실제로 잰 값**입니다. 금액은 계산하지 않습니다.
  단가는 모델과 시기에 따라 바뀌므로, 필요하면 OpenAI 가격표의 그날 단가를 토큰 수에 직접 곱하세요.
- 모델의 문장과 도구 호출은 실행마다 조금씩 다를 수 있습니다. 그래서 검사는 문장이 아니라 DB에 남은 결과를 봅니다.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_openai import ChatOpenAI

MODEL_NAME = os.environ.get("PRACTICE_OPENAI_MODEL", "gpt-6-luna")
EMBED_MODEL = os.environ.get("PRACTICE_OPENAI_EMBED_MODEL", "text-embedding-3-small")
EMBED_DIM = 256  # text-embedding-3-small은 dimensions 인자로 벡터 길이를 줄여 받을 수 있습니다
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
    """도구를 한 번에 하나씩만 부르게 합니다. 심사 결과를 보기 전에 반영 도구를 같이 부르는 일을 막습니다."""

    def bind_tools(self, tools: Any, **kwargs: Any) -> Any:
        kwargs.setdefault("parallel_tool_calls", False)
        return super().bind_tools(tools, **kwargs)


def make_schedule_model(meter: UsageMeter | None = None) -> ChatOpenAI:
    """편성 데스크 에이전트가 쓰는 실제 모델. meter를 넘기면 호출마다 토큰과 지연이 쌓입니다.

    stream_usage=True: 토큰을 흘려보내는 중(SSE)에도 마지막 조각에 실제 사용량이 실려 옵니다.
    """
    require_api_key()
    options = {"timeout": 60, "max_retries": 2, "stream_usage": True, "callbacks": [meter] if meter else None}
    if MODEL_NAME.startswith("gpt-6.2-sol"):
        return _OneToolAtATime(model=MODEL_NAME, reasoning_effort="low", use_responses_api=True, **options)
    return _OneToolAtATime(model=MODEL_NAME, reasoning_effort="none", temperature=0, **options)


# ---------------------------------------------------------------------------
# 임베딩 (규정 검색용)
# ---------------------------------------------------------------------------
EMBED_USAGE: list[dict] = []  # 임베딩 API 호출 기록: {"model", "texts", "input_tokens", "latency_ms"}
_EMBED_CACHE: dict[str, list[float]] = {}


_CLIENT: Any = None


def _embed_client() -> Any:
    """OpenAI 클라이언트를 한 번만 만들어 다시 씁니다(호출마다 새 연결을 맺지 않도록)."""
    global _CLIENT
    if _CLIENT is None:
        require_api_key()
        from openai import OpenAI

        _CLIENT = OpenAI(timeout=60, max_retries=2)
    return _CLIENT


def embed_texts(texts: list[str]) -> list[list[float]]:
    """글 여러 개를 한 번의 API 호출로 벡터로 바꿉니다. 이 프로세스에서 이미 바꾼 글은 다시 부르지 않습니다.

    (검사기는 DB를 여러 번 초기화합니다. 같은 조문을 그때마다 다시 보내지 않으려고 결과를 메모리에 잠깐 둡니다.
     저장된 값은 모두 실제 API가 돌려준 벡터입니다.)
    """
    missing = [t for t in dict.fromkeys(texts) if t not in _EMBED_CACHE]
    if missing:
        started = time.perf_counter()
        response = _embed_client().embeddings.create(model=EMBED_MODEL, input=missing, dimensions=EMBED_DIM)
        EMBED_USAGE.append({"model": response.model, "texts": len(missing), "input_tokens": int(response.usage.prompt_tokens),
                            "latency_ms": int(round((time.perf_counter() - started) * 1000))})
        for text, item in zip(missing, response.data):
            _EMBED_CACHE[text] = [round(float(v), 6) for v in item.embedding]
    return [_EMBED_CACHE[t] for t in texts]


def embed_usage_line(mark: int = 0) -> str:
    rows = EMBED_USAGE[mark:]
    return (f"임베딩 {EMBED_MODEL}({EMBED_DIM}차원) · 호출 {len(rows)}회 · 글 {sum(r['texts'] for r in rows)}개 · "
            f"입력 {sum(r['input_tokens'] for r in rows):,} 토큰 · 응답 대기 {sum(r['latency_ms'] for r in rows) / 1000:.1f}초(실측)")
