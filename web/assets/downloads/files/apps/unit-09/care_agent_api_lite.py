"""Unit 09 · care_agent_api.py(1,400여 줄)의 읽기 쉬운 축소판 — DB 없이 '같은 API 계약'만 따라 해 봅니다.

실행: uv run uvicorn care_agent_api_lite:app --app-dir apps/unit-09 --reload --port 8000
확인: http://127.0.0.1:8000/docs (Swagger) · http://127.0.0.1:8000/ (static/index.html 콘솔이 그대로 동작)
본판과 같은 것: 경로 · X-User-Id(401) · 스레드 소유자(403) · 승인 대기 중복(409) · SSE 프레임 · /resume 본문
본판과 다른 것: PostgreSQL 대신 dict + InMemorySaver, LLM 대신 RuleChatModel($0 규칙형 가짜 모델)
"""
import asyncio
import json
import re
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from pydantic import BaseModel, Field

from langchain_lecture.post_mid_db import KoreanPIIStreamMasker, mask_korean_pii
from langchain_lecture.fakes import RuleChatModel, last_tool_failed, last_tool_is, make_tool_call_msg, no_tool_results

STATIC_DIR = Path(__file__).resolve().parent / "static"
ORDERS = {"ORD-2026-1001": {"user_id": "user_alice", "amount_krw": 68000, "order_status": "DELIVERED"}}
THREAD_OWNER: dict[str, str] = {}  # thread_id → user_id (본판의 thread_sessions 테이블 역할)


@tool
def get_order_detail(order_id: str) -> str:
    """주문 원장을 조회합니다."""
    return json.dumps({"order_id": order_id, **ORDERS.get(order_id, {})}, ensure_ascii=False)


@tool
def execute_refund_ticket(order_id: str, requested_krw: int) -> str:
    """환불 티켓을 발행하고 주문을 REFUNDED로 바꿉니다(사람 승인 필요)."""
    ORDERS[order_id]["order_status"] = "REFUNDED"
    return json.dumps({"ok": True, "order_id": order_id, "ticket_status": "APPROVED"}, ensure_ascii=False)


def _since_question(msgs):  # 같은 스레드에서 새로 질문하면 '마지막 질문 이후' 대화만 보고 판단
    return msgs[max(i for i, m in enumerate(msgs) if m.type == "human"):]


def _order_id(msgs) -> str:  # 마지막 사용자 메시지에서 주문번호를 찾습니다(없으면 기본 주문).
    m = re.search(r"ORD-\d{4}-\d{4}", str(_since_question(msgs)[0].content))
    return m.group(0) if m else "ORD-2026-1001"


def latest(pred):
    return lambda msgs: pred(_since_question(msgs))


model = RuleChatModel(rules=[  # (조건, 응답) 표 — 위에서부터 처음 맞는 규칙을 고릅니다.
    (latest(last_tool_failed), "담당자가 거절하여 환불 없이 상담을 마칩니다."),
    (latest(no_tool_results), lambda msgs: ("get_order_detail", {"order_id": _order_id(msgs)})),
    (latest(last_tool_is("get_order_detail")), lambda msgs: make_tool_call_msg(
        "execute_refund_ticket", {"order_id": _order_id(msgs), "requested_krw": 68000},
        content="주문을 확인했습니다. 환불 실행 전 담당자 승인을 요청합니다.")),
], default="승인되어 환불 티켓을 발행했습니다. 주문 상태가 REFUNDED로 바뀌었습니다.")
agent = create_agent(
    model, tools=[get_order_detail, execute_refund_ticket], checkpointer=InMemorySaver(),
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"execute_refund_ticket": {"allowed_decisions": ["approve", "reject"]}})],
)
app = FastAPI(title="케어 에이전트 API (Lite)")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ChatStreamRequest(BaseModel):  # 본판 L635와 같은 계약
    thread_id: str = Field(..., min_length=3, max_length=64)
    message: str = Field(..., min_length=1, max_length=2000)
    order_id: str | None = None


class ResumeDecisionRequest(BaseModel):
    decisions: list[dict]


def require_user_session(x_user_id: str | None = Header(default=None)) -> str:
    if not x_user_id:
        raise HTTPException(status_code=401, detail="인증 세션 헤더(X-User-Id)가 필요합니다.")
    return x_user_id


def own_thread(thread_id: str, user_id: str) -> dict:
    if THREAD_OWNER.setdefault(thread_id, user_id) != user_id:
        raise HTTPException(status_code=403, detail=f"{user_id}는 타인 스레드({thread_id})에 접근할 수 없습니다.")
    return {"configurable": {"thread_id": thread_id}}


def pending_interrupt(cfg: dict) -> dict | None:
    snap = agent.get_state(cfg)
    intr = snap.tasks[0].interrupts[0] if snap.tasks and snap.tasks[0].interrupts else None
    return {"interrupt_id": intr.id, "hitl_request": intr.value} if intr else None


def sse(evt: dict) -> str:  # SSE 프레임 1개 = "data: <JSON>" + 빈 줄
    return f"data: {json.dumps(evt, ensure_ascii=False)}\n\n"


@app.get("/")
async def index_page():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health():
    return {"status": "ok", "mode": "lite", "orders": len(ORDERS)}


@app.get("/api/threads/{thread_id}/state")
async def thread_state(thread_id: str, user_id: str = Depends(require_user_session)):
    pending = pending_interrupt(own_thread(thread_id, user_id))
    return {"thread_id": thread_id, "status": "interrupted" if pending else "idle", "pending_interrupt": pending}


@app.post("/api/chat/stream")
async def chat_stream(payload: ChatStreamRequest, user_id: str = Depends(require_user_session)):
    cfg = own_thread(payload.thread_id, user_id)
    if pending_interrupt(cfg):
        raise HTTPException(status_code=409, detail="승인 대기 작업이 남아 있습니다. 먼저 /resume 하세요.")

    async def event_generator():
        yield sse({"type": "step", "node": "session_guard", "detail": f"{user_id} 소유 스레드 검증 통과"})
        async for update in agent.astream({"messages": [HumanMessage(mask_korean_pii(payload.message))]}, cfg, stream_mode="updates"):
            for node, value in update.items():
                if node == "__interrupt__":
                    yield sse({"type": "interrupt", "thread_id": payload.thread_id, "interrupt_id": value[0].id, "hitl_request": value[0].value})
                    return
                for msg in (value or {}).get("messages", []):
                    if msg.type == "tool":
                        yield sse({"type": "tool", "tool": msg.name, "order_id": json.loads(msg.content).get("order_id")})
                    elif msg.type == "ai" and msg.content:
                        masker = KoreanPIIStreamMasker()
                        for word in msg.content.split(" "):  # 토큰 스트리밍 흉내: 단어마다 프레임 1개
                            safe = masker.feed(word + " ")
                            if safe:
                                yield sse({"type": "token", "text": safe})
                            await asyncio.sleep(0.05)
                        tail = masker.flush()
                        if tail:
                            yield sse({"type": "token", "text": tail})
        yield sse({"type": "done"})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/threads/{thread_id}/resume")
async def resume(thread_id: str, body: ResumeDecisionRequest, user_id: str = Depends(require_user_session)):
    cfg = own_thread(thread_id, user_id)
    pending = pending_interrupt(cfg)
    if pending is None:
        raise HTTPException(status_code=409, detail="대기 중인 HITL 요청이 없거나 이미 처리되었습니다.")
    state = await agent.ainvoke(Command(resume={"decisions": body.decisions}), cfg)
    order_id = pending["hitl_request"]["action_requests"][0]["args"]["order_id"]
    return {"thread_id": thread_id, "status": "idle", "decision": body.decisions[0]["type"], "order_id": order_id,
            "order_status": ORDERS[order_id]["order_status"], "response_text": state["messages"][-1].content}
