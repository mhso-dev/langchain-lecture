"""Unit 09 별책 미션 · 편성 변경 승인 API — ② 에이전트 계층 (학생용 뼈대)

데이터 계층(schedule_core.py)을 도구로 감싸고, 승인이 필요한 반영은 실행 전에 멈추게 합니다.
대화 상태는 PostgresSaver로 PostgreSQL에 남깁니다. 프로세스가 죽어도 멈춘 자리에서 이어 갈 수 있습니다.

    S5  도구 · 승인 조건 · 에이전트          make_tools · needs_approval · build_agent
    S6  PostgreSQL 체크포인터 · 재개          open_checkpointer · run_review · decide_review · pending_review
"""

from __future__ import annotations

import json
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, Iterator

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, ModelCallLimitMiddleware
from langchain.tools import ToolRuntime, tool
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.types import Command

import schedule_core as core

APPROVER_ROLES = ("manager",)  # 제5조의 '편성 책임자'
SYSTEM_PROMPT = """당신은 달빛미디어센터 편성 데스크 도우미입니다. 편성표와 규정을 기억으로 답하지 않고, 도구가 돌려준 결과만 근거로 삼습니다.

변경 요청 번호(CR-네자리-두자리)를 받으면 아래 순서를 지킵니다. 도구는 한 번에 하나씩 부릅니다.
1. 먼저 judge_change_request로 심사합니다.
2. verdict가 auto_confirm 또는 needs_approval이고 status가 pending이면 apply_schedule_change를 부릅니다.
   승인이 필요한지는 시스템이 판단해 편성 책임자에게 묻습니다. 사용자에게 승인 여부를 되묻거나 대신 정하지 않습니다.
3. verdict가 reject이면 reject_change_request를 부르고, reason에 심사 결과의 reasons를 그대로 적습니다.
4. verdict가 unknown이거나 status가 pending이 아니면 기록 도구를 부르지 않고 그 사실만 알립니다.
5. 도구가 applied=false 또는 rejected=false를 돌려주면(예: NOT_APPROVER, ALREADY_DECIDED) 어떤 도구도 더 부르지 않습니다.
   돌려받은 reason 코드를 그대로 알리고 끝냅니다. 이것은 반려가 아닙니다. 요청은 그대로 남습니다.
6. 반영 도구의 결과가 JSON이 아니라 "편성 책임자가 반영을 반려했습니다. 사유: …"로 시작하는 글일 때만 사람이 반려한 것입니다.
   이때는 apply_schedule_change를 다시 부르지 않고, reject_change_request를 한 번 부르며 reason을 "편성 책임자 반려: <받은 사유>"로 적습니다.

규정을 묻는 질문에는 search_schedule_policy를 부르고 결과의 조문 번호(제N조)를 들어 답합니다. hits가 비면 규정에 없는 내용이라고 답합니다.
마지막 답은 한국어 두세 문장으로 씁니다: 요청 번호, 결과(반영·반려·처리하지 않음), 근거(reasons 코드나 조문 번호)."""

HUMAN_REJECT_PREFIX = "편성 책임자가 반영을 반려했습니다. 사유: "


def reject_decision(reason: str | None) -> dict:
    """사람의 반려 결정을 미들웨어가 받는 모양으로 만듭니다. message는 모델이 읽는 도구 메시지가 됩니다."""
    return {"type": "reject", "message": HUMAN_REJECT_PREFIX + (reason or "사유 없음")}


@dataclass
class ReviewContext:
    """이번 호출을 누가 하는지. 모델이 만드는 값이 아니라 API가 인증 결과로 채워 넘깁니다."""
    user_id: str
    role: str


def _dump(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, default=str)


# ---------------------------------------------------------------------------
# S5. 도구 · 승인 조건 · 에이전트
# ---------------------------------------------------------------------------
def make_tools(schema: str = core.DEFAULT_SCHEMA) -> list:
    """도구 4개. 도구마다 호출할 때 접속을 열고 닫습니다(요청 사이에 접속을 쥐고 있지 않습니다)."""

    @tool
    def judge_change_request(cr_id: str) -> str:
        """편성 변경 요청을 규정대로 심사합니다. 편성표를 바꾸지 않습니다. verdict: auto_confirm | needs_approval | reject"""
        with core.connect(schema) as conn:
            return _dump(core.judge_change_request(conn, cr_id))

    @tool
    def search_schedule_policy(query: str) -> str:
        """편성 변경 규정(BS-POL v1)에서 질문과 가까운 조문을 찾습니다."""
        with core.connect(schema) as conn:
            return _dump(core.search_policy(conn, query))

    @tool
    def apply_schedule_change(cr_id: str, runtime: ToolRuntime[ReviewContext]) -> str:
        """심사를 통과한 변경 요청을 편성표에 반영합니다. 승인 대상이면 편성 책임자가 승인한 뒤에만 실행됩니다."""
        # TODO(S5): runtime.context(ReviewContext)에서 호출한 사람을 읽습니다. 모델 인자로 받지 않습니다.
        #   심사 결과가 needs_approval이면: 역할이 APPROVER_ROLES에 없을 때 {'applied': False, 'cr_id', 'reason': 'NOT_APPROVER'},
        #   있으면 approved_by=ctx.user_id로 core.apply_change를 부릅니다. 그 밖에는 approved_by=None.
        #   결과는 _dump()로 JSON 문자열로 돌려줍니다.
        raise NotImplementedError("S5 · apply_schedule_change 을(를) 구현하세요")

    @tool
    def reject_change_request(cr_id: str, reason: str, runtime: ToolRuntime[ReviewContext]) -> str:
        """변경 요청을 반려로 기록합니다. 편성표는 바꾸지 않습니다. 규정 위반(reject)이거나 편성 책임자가 반려한 요청에만 씁니다."""
        ctx = runtime.context
        with core.connect(schema) as conn:
            verdict = core.judge_change_request(conn, cr_id)
            # 모델이 반려를 잘못 부르는 경우를 도구가 막습니다. 규정을 통과한 요청은 편성 책임자만 반려할 수 있습니다.
            if verdict["verdict"] in ("auto_confirm", "needs_approval") and ctx.role not in APPROVER_ROLES:
                return _dump({"rejected": False, "cr_id": cr_id, "reason": "NOT_APPROVER"})
            return _dump(core.reject_change(conn, cr_id, actor=ctx.user_id, reason=reason))

    return [judge_change_request, search_schedule_policy, apply_schedule_change, reject_change_request]


def needs_approval(schema: str, args: dict) -> bool:
    """이 반영 호출을 사람 승인 앞에서 멈춰야 하는가 — 심사 결과가 needs_approval이고 아직 pending일 때만."""
    # TODO(S5): args['cr_id']를 심사해 verdict == 'needs_approval' 이고 status == 'pending'일 때만 True.
    raise NotImplementedError("S5 · needs_approval 을(를) 구현하세요")


def approval_middleware(schema: str = core.DEFAULT_SCHEMA) -> HumanInTheLoopMiddleware:
    # TODO(S5): HumanInTheLoopMiddleware(interrupt_on={'apply_schedule_change': {...}})
    #   allowed_decisions는 ['approve', 'reject'], when에는 req.tool_call['args']로 needs_approval을 부르는 함수를 넣습니다.
    raise NotImplementedError("S5 · approval_middleware 을(를) 구현하세요")


def build_agent(model: Any, checkpointer: Any, schema: str = core.DEFAULT_SCHEMA, max_model_calls: int = 8):
    # TODO(S5): create_agent(model, tools=make_tools(schema), system_prompt=SYSTEM_PROMPT, context_schema=ReviewContext,
    #                checkpointer=checkpointer, middleware=[ModelCallLimitMiddleware(...), approval_middleware(schema)])
    raise NotImplementedError("S5 · build_agent 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S6. PostgreSQL 체크포인터 · 재개
# ---------------------------------------------------------------------------
@contextmanager
def open_checkpointer(schema: str = core.DEFAULT_SCHEMA) -> Iterator[PostgresSaver]:
    """체크포인트 테이블을 같은 스키마에 만들고(setup) PostgresSaver를 빌려줍니다."""
    # TODO(S6): PostgresSaver.from_conn_string(core.scoped_uri(schema))를 with로 열고, saver.setup()을 부른 뒤 yield saver 합니다.
    #   scoped_uri 덕분에 체크포인트 테이블이 이 미션의 스키마 안에 만들어집니다.
    raise NotImplementedError("S6 · open_checkpointer 을(를) 구현하세요")
    yield  # 구현할 때 이 줄 자리에 실제 yield가 들어갑니다(지금은 함수 모양을 유지하려고 둔 줄)


def thread_config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def pending_review(agent: Any, thread_id: str) -> dict | None:
    """이 스레드에 승인 대기가 있으면 {interrupt_id, action, args}를, 없으면 None을 돌려줍니다."""
    # TODO(S6): agent.get_state(thread_config(thread_id)).tasks 안의 interrupts를 봅니다.
    #   있으면 {'interrupt_id', 'action', 'args', 'allowed_decisions'}, 없으면 None.
    #   interrupt.value 모양: {'action_requests': [{'name','args',…}], 'review_configs': [{'allowed_decisions': […]}]}
    raise NotImplementedError("S6 · pending_review 을(를) 구현하세요")


def summarize(result: dict) -> dict:
    """에이전트 실행 결과에서 화면과 검사에 필요한 것만 꺼냅니다. results는 도구가 돌려준 JSON(이번 실행 전체)."""
    messages = result["messages"]
    tools = [c["name"] for m in messages for c in getattr(m, "tool_calls", [])]
    results = []
    for m in messages:
        if m.type == "tool":
            try:
                results.append({"tool": m.name, **json.loads(str(m.content))})
            except (json.JSONDecodeError, TypeError):
                results.append({"tool": m.name, "text": str(m.content)})
    return {"paused": bool(result.get("__interrupt__")), "answer": str(messages[-1].content), "tools": tools, "results": results}


def run_review(agent: Any, thread_id: str, message: str, context: ReviewContext) -> dict:
    return summarize(agent.invoke({"messages": [HumanMessage(content=message)]}, config=thread_config(thread_id), context=context))


def decide_review(agent: Any, thread_id: str, decision: dict, context: ReviewContext) -> dict:
    """멈춘 스레드를 사람 결정으로 재개합니다. decision 예: {"type": "approve"} · reject_decision("사유")"""
    # TODO(S6): agent.invoke(Command(resume={'decisions': [decision]}), config=thread_config(thread_id), context=context)
    #   결과를 summarize()로 정리해 돌려줍니다. (반려 결정은 reject_decision(사유)로 만듭니다 — 제공 함수)
    raise NotImplementedError("S6 · decide_review 을(를) 구현하세요")
