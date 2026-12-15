"""DayPilot FastAPI 애플리케이션 진입점 및 REST/SSE 엔드포인트."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

from daypilot.agents.planner_agent import (
    decompose_goal_with_agent,
    resolve_agent_mode,
    stream_daily_briefing,
)
from daypilot.infra.db import create_db_pool, get_db_schema, init_db_schema
from daypilot.infra.repository import (
    ConfirmationConflictError,
    DayPilotRepository,
    NotFoundError,
)
from daypilot.schemas.models import (
    BriefingRequest,
    BulkClearRequest,
    BulkClearResponse,
    ConfirmationRead,
    ConfirmationResolveRequest,
    GoalDecomposeRequest,
    GoalDecomposeResponse,
    TaskCreate,
    TaskRead,
    TaskStatusUpdate,
    TimeBlockCheckResponse,
    TimeBlockCreate,
    TimeBlockRead,
)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    schema = get_db_schema()
    pool = await create_db_pool()
    await init_db_schema(pool, schema)
    application.state.pool = pool
    application.state.schema = schema
    application.state.repo = DayPilotRepository(pool, schema)
    try:
        yield
    finally:
        await pool.close()


app = FastAPI(
    title="DayPilot API",
    version="0.1.0",
    description="AI 스마트 할일·일정 분해 & 데일리 브리핑 비서 API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8020",
        "http://127.0.0.1:8020",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(PermissionError)
async def _handle_permission_error(_request: Request, exc: PermissionError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_403_FORBIDDEN, content={"detail": str(exc)})


@app.exception_handler(LookupError)
async def _handle_not_found_error(_request: Request, exc: LookupError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})


@app.exception_handler(ConfirmationConflictError)
async def _handle_conflict_error(_request: Request, exc: ConfirmationConflictError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(exc)})


@app.exception_handler(ValueError)
async def _handle_value_error(_request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, content={"detail": str(exc)})


def require_user_id(
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> str:
    if x_user_id is None or not x_user_id.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id 헤더가 누락되었거나 비어 있습니다.",
        )
    return x_user_id.strip()


def get_repo(request: Request) -> DayPilotRepository:
    return request.app.state.repo


UserIdDep = Annotated[str, Depends(require_user_id)]
RepoDep = Annotated[DayPilotRepository, Depends(get_repo)]


@app.get("/api/health", summary="서버 및 스키마 상태 확인")
async def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "daypilot-backend",
        "db_schema": get_db_schema(),
        "agent_mode": resolve_agent_mode(),
    }


@app.post(
    "/api/goals/decompose",
    response_model=GoalDecomposeResponse,
    summary="상위 목표 자동 분해 및 하위 할일 저장",
)
async def decompose_goal(
    payload: GoalDecomposeRequest,
    user_id: UserIdDep,
    repo: RepoDep,
) -> GoalDecomposeResponse:
    subtasks, mode = await decompose_goal_with_agent(payload)
    goal_id, created_tasks = await repo.create_goal_with_tasks(user_id, payload, subtasks)
    return GoalDecomposeResponse(
        goal_id=goal_id,
        goal_title=payload.goal_title,
        tasks=created_tasks,
        agent_mode=mode,
    )


@app.get("/api/tasks", response_model=list[TaskRead], summary="현재 사용자의 할일 목록 조회")
async def list_tasks(user_id: UserIdDep, repo: RepoDep) -> list[TaskRead]:
    return await repo.list_tasks(user_id)


@app.post(
    "/api/tasks",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    summary="단일 할일 직접 등록",
)
async def create_task(payload: TaskCreate, user_id: UserIdDep, repo: RepoDep) -> TaskRead:
    return await repo.create_task(user_id, payload)


@app.patch(
    "/api/tasks/{task_id}/status",
    response_model=TaskRead,
    summary="할일 상태(TODO/IN_PROGRESS/DONE) 전환",
)
async def update_task_status(
    task_id: str,
    payload: TaskStatusUpdate,
    user_id: UserIdDep,
    repo: RepoDep,
) -> TaskRead:
    return await repo.update_task_status(user_id, task_id, payload.status)


@app.post(
    "/api/tasks/bulk-clear",
    response_model=BulkClearResponse,
    summary="할일 일괄 정리 (미완료 3건 이상 시 2단계 확인 PENDING 생성)",
)
async def bulk_clear_tasks(
    payload: BulkClearRequest,
    user_id: UserIdDep,
    repo: RepoDep,
) -> BulkClearResponse:
    return await repo.bulk_clear_tasks(user_id, payload)


@app.post(
    "/api/confirmations/{confirmation_id}/resolve",
    response_model=ConfirmationRead,
    summary="일괄 정리 2단계 확인 승인/거절 원자적 확정",
)
async def resolve_confirmation(
    confirmation_id: str,
    payload: ConfirmationResolveRequest,
    user_id: UserIdDep,
    repo: RepoDep,
) -> ConfirmationRead:
    return await repo.resolve_confirmation(user_id, confirmation_id, payload.decision)


@app.get("/api/time-blocks", response_model=list[TimeBlockRead], summary="타임블록 목록 조회")
async def list_time_blocks(user_id: UserIdDep, repo: RepoDep) -> list[TimeBlockRead]:
    return await repo.list_time_blocks(user_id)


@app.post(
    "/api/time-blocks",
    response_model=TimeBlockCheckResponse,
    status_code=status.HTTP_201_CREATED,
    summary="타임블록 등록 및 기존 일정과의 시간 충돌 결과 반환",
)
async def create_time_block(
    payload: TimeBlockCreate,
    user_id: UserIdDep,
    repo: RepoDep,
) -> TimeBlockCheckResponse:
    return await repo.create_time_block_and_check(user_id, payload)


@app.post("/api/agent/briefing/stream", summary="실시간 SSE 데일리 브리핑 스트리밍")
async def briefing_stream(
    payload: BriefingRequest,
    user_id: UserIdDep,
    repo: RepoDep,
) -> StreamingResponse:
    tasks = await repo.list_tasks(user_id)
    blocks = await repo.list_time_blocks(user_id)
    generator = stream_daily_briefing(user_id, payload.focus_date, tasks, blocks)
    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
