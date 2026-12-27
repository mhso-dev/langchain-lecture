"""가짜(결정론적) 채팅 모델 모음: API 비용 $0으로 에이전트 도구 루프·HITL·테스트를 재현합니다.

Unit 07-16 · 10-04 · 10B-03 · 11-04에서 노트북마다 다시 정의하던 가짜 모델을 한 곳에 모았습니다.

    from langchain_lecture.fakes import ScriptedChatModel, RuleChatModel, make_tool_call_msg, scripted

두 가지 종류
1. ``ScriptedChatModel`` — **대본형**: 미리 적어 둔 AIMessage를 호출 순서대로 하나씩 돌려줍니다.
   (``GenericFakeChatModel`` + ``bind_tools``가 자기 자신을 돌려주는 6줄짜리 핵심 아이디어)
2. ``RuleChatModel`` — **규칙형**: "도구 결과가 아직 없으면 → 조회 도구 호출", "조회 결과가 오면 → 환불 도구 호출"처럼
   대화 상태를 보고 응답을 고릅니다. 승인/거절에 따라 다른 답을 내야 하는 HITL 실습에 알맞습니다.
"""

from __future__ import annotations

import itertools
import json
from typing import Any, Callable, Iterator, Sequence

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import ConfigDict, Field, field_validator

__all__ = [
    "ScriptedChatModel",
    "RuleChatModel",
    "make_tool_call_msg",
    "make_parallel_tool_calls_msg",
    "scripted",
    "tool_results",
    "last_tool_result",
    "last_tool_json",
    "no_tool_results",
    "last_tool_is",
    "last_tool_failed",
    "tool_result_count_is",
    "human_contains",
]

_CALL_SEQ = itertools.count(1)


# ---------------------------------------------------------------------------
# 1. 도구 호출 메시지 만들기
# ---------------------------------------------------------------------------


def make_tool_call_msg(name: str, args: dict[str, Any] | None = None, call_id: str = "call_1", content: str = "") -> AIMessage:
    """도구 1개를 호출하는 ``AIMessage``를 1줄로 만듭니다.

    Example:
        >>> make_tool_call_msg("get_order_detail", {"order_id": "ORD-2026-1001"}, call_id="call_read_01")
    """
    return AIMessage(
        content=content,
        tool_calls=[{"name": name, "args": dict(args or {}), "id": call_id, "type": "tool_call"}],
    )


def make_parallel_tool_calls_msg(calls: Sequence[tuple[str, dict[str, Any]] | dict[str, Any]], content: str = "") -> AIMessage:
    """한 번의 응답에서 여러 도구를 **동시에** 호출하는 ``AIMessage``를 만듭니다.

    Example:
        >>> make_parallel_tool_calls_msg([("get_order_detail", {"order_id": "ORD-2026-1001"}),
        ...                               ("get_order_detail", {"order_id": "ORD-2026-1002"})])
    """
    tool_calls = []
    for i, c in enumerate(calls, 1):
        if isinstance(c, dict):
            name, args, cid = c["name"], c.get("args", {}), c.get("id") or f"call_{i}"
        else:
            name, args = c
            cid = f"call_{i}"
        tool_calls.append({"name": name, "args": dict(args), "id": cid, "type": "tool_call"})
    return AIMessage(content=content, tool_calls=tool_calls)


def _to_ai_message(step: Any) -> AIMessage:
    """대본 한 줄(str · AIMessage · ("도구", {인자}) · {"name":..,"args":..})을 AIMessage로 바꿉니다."""
    if isinstance(step, AIMessage):
        return step
    if isinstance(step, str):
        return AIMessage(content=step)
    if isinstance(step, tuple) and len(step) in (2, 3) and isinstance(step[0], str) and isinstance(step[1], dict):
        cid = step[2] if len(step) == 3 else f"call_{next(_CALL_SEQ)}"
        return make_tool_call_msg(step[0], step[1], call_id=cid)
    if isinstance(step, dict) and "name" in step:
        return make_tool_call_msg(step["name"], step.get("args", {}), call_id=step.get("id") or f"call_{next(_CALL_SEQ)}")
    raise TypeError(f"대본 항목을 AIMessage로 바꿀 수 없습니다: {step!r}")


# ---------------------------------------------------------------------------
# 2. ScriptedChatModel — 대본형 가짜 모델
# ---------------------------------------------------------------------------


class ScriptedChatModel(GenericFakeChatModel):
    """미리 적어 둔 AIMessage(도구 호출 포함)를 **호출 순서대로** 돌려주는 $0 결정론적 모델입니다.

    ``create_agent``는 내부에서 ``model.bind_tools(tools)``를 부릅니다. 진짜 모델은 도구 설명을 붙인
    새 모델을 돌려주지만, 대본형 모델은 어차피 대본대로만 답하므로 **자기 자신을 그대로 돌려주면** 됩니다.
    이 한 줄(``bind_tools → return self``)이 가짜 모델의 핵심입니다.

    Example:
        >>> model = ScriptedChatModel(messages=[
        ...     make_tool_call_msg("get_group_order", {"group_order_id": "GRP-2026-101"}),
        ...     "조회가 끝났습니다.",
        ... ])
        >>> agent = create_agent(model=model, tools=[get_group_order])

    ``messages``에는 리스트를 그대로 넣어도 됩니다(내부에서 ``iter``로 바꿉니다).
    대본보다 모델 호출이 더 많으면 ``StopIteration`` 오류가 나므로, 호출 횟수만큼 대본을 준비하세요.
    """

    @field_validator("messages", mode="before")
    @classmethod
    def _accept_list(cls, value: Any) -> Iterator[Any]:
        if isinstance(value, (list, tuple)):
            return iter([_to_ai_message(v) for v in value])
        return value

    def bind_tools(self, tools: Any, **kwargs: Any) -> "ScriptedChatModel":
        """도구 목록은 무시하고 자기 자신을 돌려줍니다(대본에 이미 도구 호출이 적혀 있으므로)."""
        return self


def scripted(*steps: Any) -> ScriptedChatModel:
    """대본 줄을 나열해 ``ScriptedChatModel``을 만드는 지름길입니다.

    각 줄은 다음 중 하나로 쓸 수 있습니다.
    - ``"최종 답변 문자열"``
    - ``("도구이름", {"인자": 값})`` 또는 ``("도구이름", {...}, "call_id")``
    - ``{"name": "도구이름", "args": {...}, "id": "call_x"}``
    - 완성된 ``AIMessage``

    Example:
        >>> model = scripted(("get_group_order", {"group_order_id": "GRP-2026-101"}), "안내 완료")
    """
    return ScriptedChatModel(messages=[_to_ai_message(s) for s in steps])


# ---------------------------------------------------------------------------
# 3. RuleChatModel — 규칙형 가짜 모델과 조건(predicate) 도우미
# ---------------------------------------------------------------------------


def tool_results(messages: Sequence[BaseMessage]) -> list[ToolMessage]:
    """대화 기록에서 도구 실행 결과(``ToolMessage``)만 순서대로 뽑습니다."""
    return [m for m in messages if isinstance(m, ToolMessage)]


def last_tool_result(messages: Sequence[BaseMessage]) -> ToolMessage | None:
    """가장 최근 도구 실행 결과(없으면 None)."""
    tms = tool_results(messages)
    return tms[-1] if tms else None


def last_tool_json(messages: Sequence[BaseMessage]) -> dict[str, Any]:
    """가장 최근 도구 결과 내용을 JSON으로 읽어 dict로 돌려줍니다(JSON이 아니면 ``{"text": 원문}``)."""
    tm = last_tool_result(messages)
    if tm is None:
        return {}
    try:
        data = json.loads(str(tm.content))
        return data if isinstance(data, dict) else {"value": data}
    except (TypeError, ValueError):
        return {"text": str(tm.content)}


def no_tool_results(messages: Sequence[BaseMessage]) -> bool:
    """조건: 아직 도구를 한 번도 실행하지 않았다(대화 첫 턴)."""
    return not tool_results(messages)


def last_tool_is(name: str) -> Callable[[Sequence[BaseMessage]], bool]:
    """조건 만들기: 가장 최근 도구 결과가 ``name`` 도구에서 왔다."""

    def _pred(messages: Sequence[BaseMessage]) -> bool:
        tm = last_tool_result(messages)
        return tm is not None and tm.name == name

    _pred.__name__ = f"last_tool_is_{name}"
    return _pred


def last_tool_failed(messages: Sequence[BaseMessage]) -> bool:
    """조건: 가장 최근 도구 결과가 실패(``status="error"``)했거나 사람이 거절(rejected)했다."""
    tm = last_tool_result(messages)
    if tm is None:
        return False
    return getattr(tm, "status", None) == "error" or "rejected" in str(tm.content).lower() or "거절" in str(tm.content)


def tool_result_count_is(n: int) -> Callable[[Sequence[BaseMessage]], bool]:
    """조건 만들기: 지금까지 도구 결과가 정확히 ``n``개 쌓였다."""

    def _pred(messages: Sequence[BaseMessage]) -> bool:
        return len(tool_results(messages)) == n

    _pred.__name__ = f"tool_result_count_is_{n}"
    return _pred


def human_contains(keyword: str) -> Callable[[Sequence[BaseMessage]], bool]:
    """조건 만들기: 가장 최근 사용자(Human) 메시지에 ``keyword``가 들어 있다."""

    def _pred(messages: Sequence[BaseMessage]) -> bool:
        humans = [m for m in messages if isinstance(m, HumanMessage)]
        return bool(humans) and keyword in str(humans[-1].content)

    _pred.__name__ = f"human_contains_{keyword}"
    return _pred


class RuleChatModel(BaseChatModel):
    """대화 기록을 보고 **위에서부터 처음 맞는 규칙**의 응답을 돌려주는 $0 결정론적 모델입니다.

    ``BaseChatModel._generate`` 같은 복잡한 코드를 노트북에 쓰지 않고, (조건, 응답) 표만 적으면 됩니다.

    - 조건(predicate): ``messages``를 받아 True/False를 돌려주는 함수
      (``no_tool_results``, ``last_tool_is("get_order_detail")``, ``last_tool_failed`` 등 제공)
    - 응답: 문자열 · ``AIMessage`` · ``("도구", {인자})`` · 또는 ``messages``를 받아 그중 하나를 돌려주는 함수

    Example (Unit 11-04 환불 승인 감사 모델과 동일한 흐름):
        >>> model = RuleChatModel(rules=[
        ...     (no_tool_results, ("get_order_detail", {"order_id": "ORD-2026-1001"}, "call_read_01")),
        ...     (last_tool_is("get_order_detail"), lambda msgs: make_tool_call_msg(
        ...         "execute_refund_ticket",
        ...         {"order_id": last_tool_json(msgs)["order_id"], "requested_krw": int(last_tool_json(msgs)["amount_krw"]),
        ...          "reason": "미개봉 반품 규정 충족"}, call_id="call_refund_01")),
        ...     (last_tool_failed, "담당자 반려 결정에 따라 원장 변경 없이 단순 안내로 전환합니다."),
        ... ], default="담당자 승인 후 환불 티켓 발행 및 주문 상태 REFUNDED 갱신을 완료했습니다.")
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    rules: list[Any] = Field(default_factory=list)
    """``[(조건 함수, 응답), ...]`` — 위에서부터 차례로 검사합니다."""
    default: Any = "요청하신 처리를 완료했습니다."
    """어떤 규칙에도 맞지 않을 때의 응답."""
    bound_tool_names: tuple[str, ...] = ()
    """``bind_tools``로 연결된 도구 이름(디버깅·출력용)."""
    call_log: list[str] = Field(default_factory=list)
    """매 호출마다 어떤 규칙이 선택되었는지 기록합니다(``"rule#1:no_tool_results"`` 등)."""

    @property
    def _llm_type(self) -> str:
        return "rule-chat-model"

    def bind_tools(self, tools: Sequence[Any], *, tool_choice: Any = None, **kwargs: Any) -> "RuleChatModel":
        """도구 이름만 기록한 복사본을 돌려줍니다(규칙/기록 목록은 원본과 공유)."""
        names = []
        for t in tools:
            name = getattr(t, "name", None)
            if name is None and isinstance(t, dict):
                name = t.get("name") or (t.get("function") or {}).get("name")
            names.append(str(name or getattr(t, "__name__", "tool")))
        copied = self.model_copy(update={"bound_tool_names": tuple(names)})
        copied.call_log = self.call_log  # 같은 기록을 공유해 원본에서도 확인 가능
        return copied

    def _respond(self, response: Any, messages: list[BaseMessage]) -> AIMessage:
        value = response(messages) if callable(response) and not isinstance(response, (AIMessage, str)) else response
        return _to_ai_message(value)

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        for idx, rule in enumerate(self.rules, 1):
            predicate, response = rule
            if predicate(messages):
                self.call_log.append(f"rule#{idx}:{getattr(predicate, '__name__', 'predicate')}")
                return ChatResult(generations=[ChatGeneration(message=self._respond(response, messages))])
        self.call_log.append("default")
        return ChatResult(generations=[ChatGeneration(message=self._respond(self.default, messages))])
