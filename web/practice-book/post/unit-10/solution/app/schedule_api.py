"""편성 변경 승인 API — ③ API 계층 (Unit 10 미션 제공 파일)

에이전트를 FastAPI로 내놓습니다. 진행 상황은 SSE로 흘려보내고, 승인 대기는 /resume으로 이어 갑니다.

    S7  서버 수명 주기 · 요청 계약 · 인증       lifespan · ReviewCreate · Decision · require_user
    S8  소유권과 승인 권한                      load_thread · require_approver
    S9  심사 시작 · SSE 스트림                  create_review · stream_review
    S10 상태 조회 · 승인/반려 · 중복 방지        review_state · resume_review

컨테이너 안에서:  uvicorn schedule_api:app --host 0.0.0.0 --port 8000  (Dockerfile의 CMD)
OPENAI_API_KEY는 컨테이너 환경변수로 받습니다. 없으면 서버가 켜지지 않습니다(컨테이너가 unhealthy로 남습니다).

모델은 실제 OpenAI 모델입니다. 답 글자는 모델이 내보내는 조각 그대로 SSE token 프레임이 되고,
done 프레임과 /resume 응답에는 그 요청이 실제로 쓴 토큰 수와 모델 응답 대기 시간이 실립니다.

인증은 본 교재 Unit 09와 같은 수업용 방식입니다: 요청 헤더 X-User-Id에 사용자 ID를 넣습니다.
실제 서비스에서는 이 자리에 로그인 세션·토큰 검증이 들어갑니다.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator, Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.types import Command
from pydantic import BaseModel, Field

import schedule_core as core
from schedule_agent import APPROVER_ROLES, ReviewContext, build_agent, reject_decision, thread_config
from schedule_model import EMBED_USAGE, MODEL_NAME, UsageMeter, make_schedule_model

STATIC_DIR = Path(__file__).resolve().parent / "static"


def fail(status: int, code: str, message: str) -> HTTPException:
    """모든 오류 응답의 모양을 하나로 맞춥니다: {"detail": {"code": ..., "message": ...}}"""
    return HTTPException(status_code=status, detail={"code": code, "message": message})


# ---------------------------------------------------------------------------
# S7. 서버 수명 주기 · 요청 계약 · 인증
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """서버가 켜질 때 한 번: 모델 준비(API 키 확인) → 테이블 확인 → 체크포인터 접속 → 에이전트 조립. 꺼질 때 접속을 닫습니다.

    이미 있는 데이터와 체크포인트는 지우지 않습니다. 그래야 재시작 뒤에 승인 대기를 이어 갈 수 있습니다.
    OPENAI_API_KEY가 없으면 make_schedule_model()이 RuntimeError를 내고 서버가 켜지지 않습니다.
    """
    schema = core.DEFAULT_SCHEMA
    meter = UsageMeter()  # 서버가 켜진 뒤의 모델 호출이 모두 쌓입니다(GET /api/usage)
    model = make_schedule_model(meter)
    core.ensure_ready(schema)
    async with AsyncPostgresSaver.from_conn_string(core.scoped_uri(schema)) as saver:
        await saver.setup()
        app.state.schema = schema
        app.state.meter = meter
        app.state.agent = build_agent(model, saver, schema)
        app.state.locks = {}  # thread_id → asyncio.Lock (같은 스레드의 재개를 한 번에 하나만)
        yield


app = FastAPI(title="달빛미디어센터 편성 변경 승인 API", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ReviewCreate(BaseModel):
    cr_id: str = Field(..., pattern=r"^CR-\d{4}-\d{2}$", description="변경 요청 번호", examples=["CR-0408-02"])


class Decision(BaseModel):
    type: Literal["approve", "reject"]
    message: str | None = Field(default=None, max_length=200, description="반려 사유(반려할 때)")


def require_user(request: Request, x_user_id: str | None = Header(default=None)) -> dict:
    """헤더의 사용자 ID가 users 테이블에 있어야 통과합니다. 없으면 401."""
    if not x_user_id and os.environ.get("PB_FAULT") == "no_auth":
        x_user_id = "u_mgr_bora"  # 훈련용 결함: 인증이 빠진 배포를 흉내 냅니다. 스모크 테스트가 이것을 잡아야 합니다.
    if not x_user_id:
        raise fail(401, "NO_SESSION", "X-User-Id 헤더가 필요합니다.")
    with core.connect(request.app.state.schema) as conn:
        user = conn.execute("SELECT user_id, name, team_id, role FROM users WHERE user_id = %s", [x_user_id]).fetchone()
    if user is None:
        raise fail(401, "UNKNOWN_USER", f"등록되지 않은 사용자입니다: {x_user_id}")
    return user


# ---------------------------------------------------------------------------
# S8. 소유권과 승인 권한
# ---------------------------------------------------------------------------
def load_thread(request: Request, thread_id: str, user: dict) -> dict:
    """스레드를 찾고, 볼 자격을 확인합니다. 없는 스레드 404 · 남의 스레드 403(편성 책임자는 모두 볼 수 있음)."""
    with core.connect(request.app.state.schema) as conn:
        row = conn.execute("SELECT thread_id, owner_id, cr_id FROM review_threads WHERE thread_id = %s", [thread_id]).fetchone()
    if row is None:
        raise fail(404, "NO_THREAD", f"없는 심사 스레드입니다: {thread_id}")
    if row["owner_id"] != user["user_id"] and user["role"] not in APPROVER_ROLES:
        raise fail(403, "NOT_OWNER", f"{user['user_id']}는 다른 사람의 심사 스레드를 볼 수 없습니다.")
    return row


def require_approver(user: dict) -> None:
    if user["role"] not in APPROVER_ROLES:
        raise fail(403, "NOT_APPROVER", "승인·반려는 편성 책임자만 할 수 있습니다.")


# ---------------------------------------------------------------------------
# 공통 조회
# ---------------------------------------------------------------------------
def describe_interrupt(intr: Any) -> dict:
    """LangGraph의 Interrupt 객체에서 화면에 필요한 것만 꺼냅니다."""
    action = intr.value["action_requests"][0]
    return {"interrupt_id": intr.id, "action": action["name"], "args": action["args"],
            "allowed_decisions": intr.value["review_configs"][0]["allowed_decisions"]}


async def pending_interrupt(agent: Any, thread_id: str) -> dict | None:
    """체크포인트에 저장된 상태를 읽어, 이 스레드에 승인 대기가 있으면 그 내용을 돌려줍니다."""
    snapshot = await agent.aget_state(thread_config(thread_id))
    for task in snapshot.tasks:
        for intr in task.interrupts:
            return describe_interrupt(intr)
    return None


def cr_row(schema: str, cr_id: str) -> dict | None:
    with core.connect(schema) as conn:
        return conn.execute("SELECT cr_id, slot_id, kind, reason, status, requested_by, decided_by FROM change_requests WHERE cr_id = %s",
                            [cr_id]).fetchone()


def tool_payload(content: Any) -> dict:
    """도구 메시지 내용을 dict로. 도구는 JSON을 돌려주지만, 사람이 반려하면 미들웨어가 넣은 평범한 글이 옵니다."""
    try:
        data = json.loads(str(content))
        return data if isinstance(data, dict) else {"text": str(content)}
    except json.JSONDecodeError:
        return {"text": str(content)}


def redact(text: str) -> str:
    """오류 글에 키처럼 보이는 문자열이 섞여 있으면 가립니다."""
    return re.sub(r"sk-[A-Za-z0-9_\-]{8,}", "sk-…", text)


def sse(event: dict) -> str:
    """SSE 프레임 1개 = 'data: <JSON>' 한 줄 + 빈 줄."""
    return f"data: {json.dumps(event, ensure_ascii=False, default=str)}\n\n"


@app.get("/")
def console_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "console.html")


@app.get("/health")
def health(request: Request) -> dict:
    with core.connect(request.app.state.schema) as conn:
        counts = core.table_counts(conn)
    return {"status": "ok", "version": os.environ.get("APP_VERSION", "dev"), "schema": request.app.state.schema,
            "model": MODEL_NAME, **counts}


@app.get("/api/usage")
def usage(request: Request, user: dict = Depends(require_user)) -> dict:
    """서버가 켜진 뒤 실제로 쓴 양: 채팅 모델(호출 수·토큰·응답 대기)과 임베딩(호출 수·토큰). 금액은 계산하지 않습니다."""
    return {"chat": request.app.state.meter.since(0),
            "embedding": {"calls": len(EMBED_USAGE), "input_tokens": sum(r["input_tokens"] for r in EMBED_USAGE),
                          "latency_ms": sum(r["latency_ms"] for r in EMBED_USAGE)}}


@app.get("/api/me")
def me(user: dict = Depends(require_user)) -> dict:
    return {**user, "can_approve": user["role"] in APPROVER_ROLES}


@app.get("/api/change-requests")
def list_change_requests(request: Request, user: dict = Depends(require_user)) -> list[dict]:
    with core.connect(request.app.state.schema) as conn:
        return conn.execute("SELECT cr_id, slot_id, kind, reason, status, requested_by, decided_by FROM change_requests ORDER BY cr_id").fetchall()


@app.get("/api/schedule")
def list_schedule(request: Request, date: str, user: dict = Depends(require_user)) -> list[dict]:
    with core.connect(request.app.state.schema) as conn:
        rows = conn.execute("SELECT slot_id, to_char(start_at, 'HH24:MI') AS start, to_char(end_at, 'HH24:MI') AS \"end\", channel, program, team_id, status"
                            " FROM slots WHERE start_at::date = %s::date ORDER BY channel, start_at", [date]).fetchall()
    return rows


# ---------------------------------------------------------------------------
# S9. 심사 시작 · SSE 스트림
# ---------------------------------------------------------------------------
@app.post("/api/reviews", status_code=201)
async def create_review(body: ReviewCreate, request: Request, user: dict = Depends(require_user)) -> dict:
    """변경 요청 하나에 대한 심사 스레드를 만듭니다. 이미 결정된 요청이나 승인 대기 중인 요청은 409."""
    schema, agent = request.app.state.schema, request.app.state.agent
    cr = cr_row(schema, body.cr_id)
    if cr is None:
        raise fail(404, "NO_CHANGE_REQUEST", f"없는 변경 요청입니다: {body.cr_id}")
    if cr["status"] != "pending":
        raise fail(409, "ALREADY_DECIDED", f"{body.cr_id}는 이미 {cr['status']} 상태입니다.")
    with core.connect(schema) as conn:
        earlier = [r["thread_id"] for r in conn.execute("SELECT thread_id FROM review_threads WHERE cr_id = %s", [body.cr_id])]
    for thread_id in earlier:
        if await pending_interrupt(agent, thread_id):
            raise fail(409, "REVIEW_IN_PROGRESS", f"{body.cr_id}는 이미 승인 대기 중입니다(스레드 {thread_id}).")
    thread_id = f"rv-{body.cr_id}-{uuid.uuid4().hex[:8]}"
    with core.connect(schema) as conn:
        conn.execute("INSERT INTO review_threads (thread_id, owner_id, cr_id) VALUES (%s, %s, %s)", [thread_id, user["user_id"], body.cr_id])
    return {"thread_id": thread_id, "cr_id": body.cr_id, "owner_id": user["user_id"]}


@app.post("/api/reviews/{thread_id}/stream")
async def stream_review(thread_id: str, request: Request, user: dict = Depends(require_user)) -> StreamingResponse:
    """심사를 실행하며 진행 상황을 SSE로 보냅니다. 프레임 type: step · tool_call · tool_result · token · interrupt · error · done"""
    thread = load_thread(request, thread_id, user)
    agent = request.app.state.agent
    if await pending_interrupt(agent, thread_id):
        raise fail(409, "PENDING_APPROVAL", "승인 대기 중인 심사입니다. 먼저 /resume으로 결정하세요.")
    context = ReviewContext(user_id=user["user_id"], role=user["role"])

    async def frames() -> AsyncIterator[str]:
        yield sse({"type": "step", "detail": f"{user['user_id']} · 스레드 {thread_id} 접근 확인"})
        status = "idle"
        meter = UsageMeter()  # 이 요청 하나가 쓴 양만 셉니다
        question = HumanMessage(content=f"{thread['cr_id']} 심사해 줘")
        config = {**thread_config(thread_id), "callbacks": [meter]}
        try:
            # updates: 단계가 끝날 때마다(도구 호출·도구 결과·멈춤) / messages: 모델이 글자를 내보낼 때마다
            async for mode, chunk in agent.astream({"messages": [question]}, config, context=context, stream_mode=["updates", "messages"]):
                if mode == "messages":
                    piece, _meta = chunk
                    if piece.type == "AIMessageChunk" and isinstance(piece.content, str) and piece.content:
                        yield sse({"type": "token", "text": piece.content})  # 모델이 보낸 조각 그대로
                    continue
                for node, value in chunk.items():
                    if node == "__interrupt__":
                        status = "interrupted"
                        yield sse({"type": "interrupt", "thread_id": thread_id, "pending": describe_interrupt(value[0])})
                        continue
                    for msg in (value or {}).get("messages", []):
                        if msg.type == "ai":
                            for call in msg.tool_calls:
                                yield sse({"type": "tool_call", "tool": call["name"], "args": call["args"]})
                        elif msg.type == "tool":
                            yield sse({"type": "tool_result", "tool": msg.name, "result": tool_payload(msg.content)})
        except Exception as exc:  # 모델 호출 실패(키 만료·한도·네트워크)를 숨기지 않고 프레임으로 알립니다
            yield sse({"type": "error", "code": "MODEL_CALL_FAILED", "message": f"{type(exc).__name__}: {redact(str(exc))[:200]}"})
            status = "failed"
        yield sse({"type": "done", "status": status, "usage": meter.since(0)})

    return StreamingResponse(frames(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# ---------------------------------------------------------------------------
# S10. 상태 조회 · 승인/반려 · 중복 방지
# ---------------------------------------------------------------------------
@app.get("/api/reviews/{thread_id}")
async def review_state(thread_id: str, request: Request, user: dict = Depends(require_user)) -> dict:
    thread = load_thread(request, thread_id, user)
    pending = await pending_interrupt(request.app.state.agent, thread_id)
    return {"thread_id": thread_id, "owner_id": thread["owner_id"], "status": "interrupted" if pending else "idle",
            "pending": pending, "change_request": cr_row(request.app.state.schema, thread["cr_id"])}


@app.post("/api/reviews/{thread_id}/resume")
async def resume_review(thread_id: str, body: Decision, request: Request, user: dict = Depends(require_user)) -> dict:
    """승인 대기 중인 심사를 사람 결정으로 이어 갑니다. 대기가 없거나 이미 처리 중이면 409."""
    thread = load_thread(request, thread_id, user)
    require_approver(user)
    agent = request.app.state.agent
    lock = request.app.state.locks.setdefault(thread_id, asyncio.Lock())
    if lock.locked():
        raise fail(409, "RESUME_IN_PROGRESS", "이 심사는 지금 다른 요청이 처리하고 있습니다.")
    async with lock:
        if await pending_interrupt(agent, thread_id) is None:
            raise fail(409, "NOT_PENDING", "승인 대기 중인 요청이 없거나 이미 처리되었습니다.")
        decision = reject_decision(body.message) if body.type == "reject" else {"type": "approve"}
        meter = UsageMeter()
        try:
            result = await agent.ainvoke(Command(resume={"decisions": [decision]}), {**thread_config(thread_id), "callbacks": [meter]},
                                         context=ReviewContext(user_id=user["user_id"], role=user["role"]))
        except Exception as exc:
            raise fail(502, "MODEL_CALL_FAILED", f"모델 호출에 실패했습니다 — {type(exc).__name__}: {redact(str(exc))[:200]}") from exc
    return {"thread_id": thread_id, "status": "idle", "decision": body.type,
            "change_request": cr_row(request.app.state.schema, thread["cr_id"]), "answer": str(result["messages"][-1].content),
            "usage": meter.since(0)}


@app.get("/api/inbox")
async def approval_inbox(request: Request, user: dict = Depends(require_user)) -> list[dict]:
    """편성 책임자의 승인 대기함: 멈춰 있는 심사 스레드 목록."""
    require_approver(user)
    with core.connect(request.app.state.schema) as conn:
        threads = conn.execute("SELECT t.thread_id, t.owner_id, t.cr_id, c.kind, c.reason, c.slot_id FROM review_threads t"
                               " JOIN change_requests c USING (cr_id) WHERE c.status = 'pending' ORDER BY t.created_at").fetchall()
    waiting = []
    for t in threads:
        if await pending_interrupt(request.app.state.agent, t["thread_id"]):
            with core.connect(request.app.state.schema) as conn:
                verdict = core.judge_change_request(conn, t["cr_id"])
            waiting.append({**t, "reasons": verdict["reasons"], "moves": verdict["moves"], "program": verdict["program"]})
    return waiting


@app.post("/api/admin/reset")
def reset_all(request: Request, user: dict = Depends(require_user)) -> dict:
    """실습용: 편성표·요청·체크포인트를 처음 상태로 되돌립니다(편성 책임자만)."""
    require_approver(user)
    request.app.state.locks.clear()
    return core.reset_data(request.app.state.schema)
