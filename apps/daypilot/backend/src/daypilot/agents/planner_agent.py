"""LangChain v1 (`create_agent` + `@tool`) 기반 DayPilot 목표 분해 & 브리핑 에이전트."""

from __future__ import annotations

import asyncio
import json
import os
from collections.abc import AsyncIterator, Sequence
from datetime import date, timedelta
from typing import Any

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import BaseTool, tool
from pydantic import Field

from daypilot.domain.scheduler import detect_time_conflicts, validate_subtask_deadlines
from daypilot.schemas.models import (
    GoalDecomposeRequest,
    KST,
    SuggestedSubtask,
    TaskPriority,
    TaskRead,
    TaskStatus,
    TimeBlockRead,
)

MAX_SUBTASK_TITLE_LEN = 200


def _shorten_goal_title(raw_title: str, max_chars: int = 120) -> str:
    cleaned = " ".join(raw_title.split()) or raw_title.strip() or "목표"
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[: max_chars - 1].rstrip() + "…"


def _clamp_subtask_title(raw_title: str, max_len: int = MAX_SUBTASK_TITLE_LEN) -> str:
    cleaned = raw_title.strip() or "세부 할일"
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max_len - 1].rstrip() + "…"


@tool
def calculate_focus_budget(daily_focus_hours: float, subtask_count: int = 4) -> str:
    """일일 집중 가능 시간(시간 단위)을 하위 할일 수로 나누어 권장 소요 분(minutes) 예산을 계산한다."""
    total_minutes = max(40, int(round(daily_focus_hours * 60)))
    per_task = max(15, min(180, total_minutes // max(1, subtask_count)))
    return json.dumps({"total_minutes": total_minutes, "per_task_minutes": per_task}, ensure_ascii=False)


class DeterministicDayPilotChatModel(BaseChatModel):
    """내부 회귀 테스트가 명시적으로 선택하는 도구 호출용 모델입니다."""

    bound_tool_names: list[str] = Field(default_factory=list)

    @property
    def _llm_type(self) -> str:
        return "daypilot-deterministic-chat"

    def bind_tools(self, tools: Sequence[dict[str, Any] | type | Any], **kwargs: Any) -> BaseChatModel:
        names: list[str] = []
        for t in tools:
            if isinstance(t, BaseTool):
                names.append(t.name)
            elif hasattr(t, "__name__"):
                names.append(t.__name__)
        return self.model_copy(update={"bound_tool_names": names})

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        user_payload: dict[str, Any] = {}
        tool_output: dict[str, Any] | None = None

        for msg in messages:
            if msg.type == "human" and isinstance(msg.content, str):
                try:
                    user_payload = json.loads(msg.content)
                except json.JSONDecodeError:
                    user_payload = {"raw": msg.content}
            elif isinstance(msg, ToolMessage) and isinstance(msg.content, str):
                try:
                    tool_output = json.loads(msg.content)
                except json.JSONDecodeError:
                    tool_output = {"raw": msg.content}

        # 1단계: 도구가 바인딩되어 있고 아직 ToolMessage가 없다면 실제 @tool 호출 발행
        if "calculate_focus_budget" in self.bound_tool_names and tool_output is None and "goal_title" in user_payload:
            ai_call = AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "calculate_focus_budget",
                        "args": {
                            "daily_focus_hours": float(user_payload.get("daily_focus_hours", 4.0)),
                            "subtask_count": 4,
                        },
                        "id": "call_focus_budget_01",
                        "type": "tool_call",
                    }
                ],
            )
            return ChatResult(generations=[ChatGeneration(message=ai_call)])

        # 2단계: 목표 분해 최종 JSON 생성 (200자 목표 제목도 안전하게 요약 부착)
        if "goal_title" in user_payload:
            title = _shorten_goal_title(str(user_payload["goal_title"]), max_chars=120)
            target = date.fromisoformat(str(user_payload["target_date"]))
            today = min(date.today(), target)
            span_days = max(0, (target - today).days)
            mins = int((tool_output or {}).get("per_task_minutes", 45))

            plan = [
                {
                    "title": f"[설계] {title} 핵심 요구사항 및 완료 기준 정의",
                    "priority": "HIGH",
                    "estimated_minutes": mins,
                    "due_date": (today + timedelta(days=min(span_days, max(0, span_days // 4)))).isoformat(),
                },
                {
                    "title": f"[구현 1] {title} 핵심 모듈 및 데이터 흐름 작성",
                    "priority": "HIGH",
                    "estimated_minutes": min(240, mins + 15),
                    "due_date": (today + timedelta(days=min(span_days, max(0, span_days // 2)))).isoformat(),
                },
                {
                    "title": f"[구현 2] {title} 예외 처리 및 통합 연결",
                    "priority": "MEDIUM",
                    "estimated_minutes": mins,
                    "due_date": (today + timedelta(days=min(span_days, max(0, (span_days * 3) // 4)))).isoformat(),
                },
                {
                    "title": f"[검증] {title} 테스트 실행 및 최종 점검",
                    "priority": "MEDIUM",
                    "estimated_minutes": max(20, mins - 10),
                    "due_date": target.isoformat(),
                },
            ]
            return ChatResult(
                generations=[ChatGeneration(message=AIMessage(content=json.dumps({"subtasks": plan}, ensure_ascii=False)))]
            )

        # 브리핑 요청 처리
        focus_date = user_payload.get("focus_date", "")
        todo_cnt = user_payload.get("todo_count", 0)
        doing_cnt = user_payload.get("in_progress_count", 0)
        done_cnt = user_payload.get("done_count", 0)
        blk_cnt = user_payload.get("block_count", 0)
        conflict_cnt = user_payload.get("conflict_count", 0)
        top_task = user_payload.get("top_task_title") or "등록된 최우선 할일 없음"

        text = (
            f"📅 **{focus_date} DayPilot 데일리 브리핑**\n"
            f"- 할일 현황: 대기 {todo_cnt}건 · 진행 중 {doing_cnt}건 · 완료 {done_cnt}건\n"
            f"- 타임블록: 총 {blk_cnt}개 일정 등록 (시간 충돌 {conflict_cnt}건)\n"
            f"- 오늘의 최우선 집중 추천: **{top_task}**\n"
        )
        if conflict_cnt > 0:
            text += "- ⚠️ 겹치는 타임블록이 감지되었습니다. 오전 집중 블록 전에 일정을 먼저 조정하세요."
        else:
            text += "- ✅ 일정 충돌이 없습니다. 가장 우선순위가 높은 작업부터 타임블록에 배치해 보세요!"
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=text))])


def resolve_agent_mode() -> str:
    requested = os.environ.get("DAYPILOT_AGENT_MODE", "llm").strip().lower()
    if requested not in {"llm", "deterministic"}:
        raise ValueError("지원하지 않는 DAYPILOT_AGENT_MODE입니다.")
    return requested


def _build_chat_model(mode: str) -> BaseChatModel:
    if mode == "deterministic":
        return DeterministicDayPilotChatModel()

    load_dotenv()
    if not os.getenv("OPENAI_API_KEY", "").strip():
        raise RuntimeError("목표 분해와 브리핑에는 .env의 OPENAI_API_KEY가 필요합니다.")
    return init_chat_model("openai:gpt-6-luna", reasoning_effort="none", temperature=0)


async def decompose_goal_with_agent(req: GoalDecomposeRequest) -> tuple[list[SuggestedSubtask], str]:
    """LangChain v1 `create_agent` 그래프를 실행해 상위 목표를 3~4개 하위 할일로 분해한다."""
    mode = resolve_agent_mode()
    agent = create_agent(
        model=_build_chat_model(mode),
        tools=[calculate_focus_budget],
        system_prompt=(
            "당신은 DayPilot 목표 분해 플래너입니다. calculate_focus_budget 도구를 호출한 뒤 "
            '{"subtasks": [{"title": ..., "priority": "HIGH|MEDIUM|LOW", "estimated_minutes": 45, "due_date": "YYYY-MM-DD"}]} '
            "형식의 순수 JSON으로 하위 할 일 3~4개를 반환하십시오. 각 title은 200자 이하이며 모든 due_date는 target_date 이하여야 합니다."
        ),
    )
    prompt_json = json.dumps(
        {
            "goal_title": req.goal_title,
            "target_date": req.target_date.isoformat(),
            "daily_focus_hours": req.daily_focus_hours,
        },
        ensure_ascii=False,
    )
    result = await agent.ainvoke({"messages": [{"role": "user", "content": prompt_json}]})
    final_content = result["messages"][-1].text.strip()
    if final_content.startswith("```"):
        final_content = final_content.strip("`").removeprefix("json").strip()

    parsed = json.loads(final_content)
    subtasks = [
        SuggestedSubtask(
            title=_clamp_subtask_title(str(item["title"])),
            priority=TaskPriority(item["priority"]),
            estimated_minutes=int(item["estimated_minutes"]),
            due_date=min(date.fromisoformat(item["due_date"]), req.target_date),
        )
        for item in parsed["subtasks"]
    ]
    return validate_subtask_deadlines(subtasks, req.target_date), mode


def _count_pairwise_conflicts(blocks: Sequence[TimeBlockRead]) -> int:
    total = 0
    for idx, current in enumerate(blocks):
        prior = blocks[:idx]
        if prior:
            total += len(detect_time_conflicts(current.start_at, current.end_at, prior))
    return total


async def stream_daily_briefing(
    user_id: str,
    focus_date: str,
    tasks: Sequence[TaskRead],
    blocks: Sequence[TimeBlockRead],
) -> AsyncIterator[str]:
    """사용자의 할일·타임블록 현황을 분석해 SSE(`token`, `summary`, `done`) 이벤트를 스트리밍한다."""
    mode = resolve_agent_mode()
    day_blocks = [b for b in blocks if b.start_at.astimezone(KST).strftime("%Y-%m-%d") == focus_date]
    conflict_count = _count_pairwise_conflicts(day_blocks)

    todo_tasks = [t for t in tasks if t.status == TaskStatus.TODO]
    doing_tasks = [t for t in tasks if t.status == TaskStatus.IN_PROGRESS]
    done_tasks = [t for t in tasks if t.status == TaskStatus.DONE]
    prioritized = sorted(doing_tasks + todo_tasks, key=lambda t: 0 if t.priority == TaskPriority.HIGH else 1)

    summary_payload = {
        "user_id": user_id,
        "focus_date": focus_date,
        "todo_count": len(todo_tasks),
        "in_progress_count": len(doing_tasks),
        "done_count": len(done_tasks),
        "block_count": len(day_blocks),
        "conflict_count": conflict_count,
        "top_task_title": prioritized[0].title if prioritized else None,
        "agent_mode": mode,
    }

    agent = create_agent(
        model=_build_chat_model(mode),
        tools=[],
        system_prompt="당신은 DayPilot 데일리 브리핑 비서입니다. 간결하고 실행 지향적인 한국어 브리핑을 작성하십시오.",
    )
    result = await agent.ainvoke({"messages": [{"role": "user", "content": json.dumps(summary_payload, ensure_ascii=False)}]})
    briefing_text = result["messages"][-1].text

    chunk_size = 18
    for i in range(0, len(briefing_text), chunk_size):
        piece = briefing_text[i : i + chunk_size]
        yield f"event: token\ndata: {json.dumps({'text': piece}, ensure_ascii=False)}\n\n"
        await asyncio.sleep(0.005)

    yield f"event: summary\ndata: {json.dumps(summary_payload, ensure_ascii=False)}\n\n"
    yield f"event: done\ndata: {json.dumps({'status': 'completed'}, ensure_ascii=False)}\n\n"
