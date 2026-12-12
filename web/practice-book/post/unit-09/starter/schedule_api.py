"""Unit 09 별책 미션 · 편성 변경 승인 API — ③ API 계층 (학생용 뼈대)

에이전트를 FastAPI로 내놓습니다. 진행 상황은 SSE로 흘려보내고, 승인 대기는 /resume으로 이어 갑니다.

    S7  서버 수명 주기 · 요청 계약 · 인증       lifespan · ReviewCreate · Decision · require_user
    S8  소유권과 승인 권한                      load_thread · require_approver
    S9  심사 시작 · SSE 스트림                  create_review · stream_review
    S10 상태 조회 · 승인/반려 · 중복 방지        review_state · resume_review

실행 (저장소 루트에서 — .env의 OPENAI_API_KEY를 읽습니다. 키가 없으면 서버가 켜지지 않습니다):
    uv run uvicorn schedule_api:app --app-dir web/practice-book/post/unit-09/solution --port 18090
확인: http://127.0.0.1:18090/docs (계약) · http://127.0.0.1:18090/ (브라우저 콘솔)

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
    # TODO(S7): ① schema = 환경변수 PB_U09_SCHEMA (없으면 core.DEFAULT_SCHEMA), meter = UsageMeter(), model = make_schedule_model(meter)
    #      (키가 없으면 make_schedule_model이 RuntimeError를 냅니다. 잡지 마세요 — 서버가 켜지지 않는 것이 맞습니다.)
    #   ② core.ensure_ready(schema) → async with AsyncPostgresSaver.from_conn_string(core.scoped_uri(schema)) as saver: await saver.setup()
    #   ③ app.state.schema, app.state.meter, app.state.agent(build_agent(model, saver, schema)), app.state.locks = {} 를 채우고 yield
    #   주의: 여기서 데이터를 지우면 재시작 뒤 승인 대기가 사라집니다.
    raise NotImplementedError("S7 · lifespan 을(를) 구현하세요")
    yield  # 구현할 때 이 줄 자리에 실제 yield가 들어갑니다(지금은 함수 모양을 유지하려고 둔 줄)


app = FastAPI(title="달빛미디어센터 편성 변경 승인 API", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ReviewCreate(BaseModel):
    # TODO(S7): 요청 번호 형식(CR-네자리-두자리)을 Field의 pattern으로 검증하세요. 지금은 아무 문자열이나 통과합니다.
    cr_id: str = Field(..., description="변경 요청 번호", examples=["CR-0408-02"])


class Decision(BaseModel):
    # TODO(S7): 허용할 결정은 "approve"와 "reject" 둘뿐입니다. Literal로 좁히세요.
    type: str
    message: str | None = Field(default=None, max_length=200, description="반려 사유(반려할 때)")


def require_user(request: Request, x_user_id: str | None = Header(default=None)) -> dict:
    """헤더의 사용자 ID가 users 테이블에 있어야 통과합니다. 없으면 401."""
    # TODO(S7): 헤더가 없으면 fail(401, 'NO_SESSION', …), users 테이블에 없으면 fail(401, 'UNKNOWN_USER', …)를 raise.
    #   통과하면 {'user_id','name','team_id','role'} 행을 돌려줍니다.
    raise NotImplementedError("S7 · require_user 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S8. 소유권과 승인 권한
# ---------------------------------------------------------------------------
def load_thread(request: Request, thread_id: str, user: dict) -> dict:
    """스레드를 찾고, 볼 자격을 확인합니다. 없는 스레드 404 · 남의 스레드 403(편성 책임자는 모두 볼 수 있음)."""
    # TODO(S8): review_threads에서 thread_id를 찾습니다. 없으면 fail(404, 'NO_THREAD', …)
    #   owner_id가 본인이 아니고 역할이 APPROVER_ROLES에도 없으면 fail(403, 'NOT_OWNER', …)
    #   통과하면 {'thread_id','owner_id','cr_id'} 행을 돌려줍니다.
    raise NotImplementedError("S8 · load_thread 을(를) 구현하세요")


def require_approver(user: dict) -> None:
    # TODO(S8): user['role']이 APPROVER_ROLES에 없으면 fail(403, 'NOT_APPROVER', …)를 raise.
    raise NotImplementedError("S8 · require_approver 을(를) 구현하세요")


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
    return {"status": "ok", "schema": request.app.state.schema, "model": MODEL_NAME, **counts}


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
    # TODO(S9): ① cr_row()가 None이면 404 NO_CHANGE_REQUEST, status가 pending이 아니면 409 ALREADY_DECIDED
    #   ② 같은 요청의 기존 스레드 중 pending_interrupt()가 있는 것이 있으면 409 REVIEW_IN_PROGRESS
    #   ③ thread_id = f"rv-{cr_id}-{uuid.uuid4().hex[:8]}" 로 review_threads에 주인과 함께 기록
    #   반환: {'thread_id', 'cr_id', 'owner_id'}
    raise NotImplementedError("S9 · create_review 을(를) 구현하세요")


@app.post("/api/reviews/{thread_id}/stream")
async def stream_review(thread_id: str, request: Request, user: dict = Depends(require_user)) -> StreamingResponse:
    """심사를 실행하며 진행 상황을 SSE로 보냅니다. 프레임 type: step · tool_call · tool_result · token · interrupt · error · done"""
    # TODO(S9): ① load_thread()로 자격 확인 → 이미 승인 대기면 409 PENDING_APPROVAL
    #   ② async 제너레이터 frames()를 만들어 StreamingResponse(frames(), media_type='text/event-stream')로 돌려줍니다.
    #   ③ frames 안: 첫 프레임 step → meter = UsageMeter() (이 요청만 셉니다),
    #      config = {**thread_config(thread_id), 'callbacks': [meter]}
    #      async for mode, chunk in agent.astream({'messages': [HumanMessage(f'{cr_id} 심사해 줘')]}, config,
    #                                             context=ReviewContext(...), stream_mode=['updates', 'messages']):
    #      mode == 'messages': chunk는 (조각, 메타). 조각이 AIMessageChunk이고 content가 빈 문자열이 아니면 token 프레임(text=조각.content)
    #      mode == 'updates' : '__interrupt__' → interrupt 프레임(pending=describe_interrupt(value[0])),
    #                          ai 메시지의 tool_calls → tool_call 프레임, tool 메시지 → tool_result 프레임(result=tool_payload(msg.content))
    #      모델 호출이 실패하면(예외) error 프레임(code='MODEL_CALL_FAILED')을 보내고 status='failed'
    #   ④ 마지막 프레임은 항상 done: {'type': 'done', 'status': 'interrupted'|'idle'|'failed', 'usage': meter.since(0)}. 프레임은 sse()로 만듭니다.
    raise NotImplementedError("S9 · stream_review 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S10. 상태 조회 · 승인/반려 · 중복 방지
# ---------------------------------------------------------------------------
@app.get("/api/reviews/{thread_id}")
async def review_state(thread_id: str, request: Request, user: dict = Depends(require_user)) -> dict:
    # TODO(S10): load_thread() → pending_interrupt()
    #   반환: {'thread_id','owner_id','status': 'interrupted' 또는 'idle','pending','change_request': cr_row(...)}
    raise NotImplementedError("S10 · review_state 을(를) 구현하세요")


@app.post("/api/reviews/{thread_id}/resume")
async def resume_review(thread_id: str, body: Decision, request: Request, user: dict = Depends(require_user)) -> dict:
    """승인 대기 중인 심사를 사람 결정으로 이어 갑니다. 대기가 없거나 이미 처리 중이면 409."""
    # TODO(S10): ① load_thread() → require_approver()  (권한 없는 요청이 대기를 소모하면 안 됩니다)
    #   ② request.app.state.locks에서 스레드별 asyncio.Lock을 꺼냅니다. 이미 잠겨 있으면 409 RESUME_IN_PROGRESS
    #   ③ 잠근 뒤 pending_interrupt()가 None이면 409 NOT_PENDING
    #   ④ 결정 = reject_decision(body.message) 또는 {'type': 'approve'}, meter = UsageMeter()
    #      agent.ainvoke(Command(resume={'decisions': [결정]}), {**thread_config(thread_id), 'callbacks': [meter]}, context=ReviewContext(...))
    #      모델 호출이 실패하면 fail(502, 'MODEL_CALL_FAILED', …)
    #   반환: {'thread_id','status': 'idle','decision','change_request': cr_row(...),'answer','usage': meter.since(0)}
    raise NotImplementedError("S10 · resume_review 을(를) 구현하세요")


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
