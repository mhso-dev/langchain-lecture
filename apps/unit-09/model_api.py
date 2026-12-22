"""Unit 09 · 03a/06/07 모델 서비스 API — 질문 하나를 받아 답 하나를 JSON으로 돌려줍니다.

03a 첫 질문은 노트북의 build_ask_app과 테스트 더블로 확인합니다. 이 파일은 비교할 기준 서버입니다.
서버를 따로 띄우면 실제 모델 호출에 비용이 발생할 수 있습니다.

실행(실제 모델): MODEL_API_TOKEN과 OPENAI_API_KEY를 루트 .env에 넣은 뒤
    uv run uvicorn model_api:app --app-dir apps/unit-09 --env-file .env --port 8010
확인: http://127.0.0.1:8010/docs (Swagger) · http://127.0.0.1:8010/openapi.json (계약 문서)

이 서버가 지키는 약속
  - POST /api/ask   {"question": "..."} → {"answer": "...", "model": "...", "request_id": "..."}
  - GET  /health    인증 없이 서버 상태만 알려 줍니다(비밀값은 절대 싣지 않습니다).
  - 호출하는 서버는 Authorization: Bearer <MODEL_API_TOKEN> 헤더로 자신을 증명합니다.
  - 모델 키(OPENAI_API_KEY)는 이 서버만 가집니다. 호출하는 쪽에는 주지 않습니다.
  - 실패는 언제나 {"error": {"code", "message", "request_id"}} 한 가지 모양으로 돌려줍니다.

테스트와 노트북은 create_app(engine=FakeAnswerEngine(), token="local-practice-token")처럼 답변 엔진만 바꿔 끼워
모델 키 없이 같은 API 계약을 검증합니다. 기존 care_agent_api.py와는 서로 독립입니다.
"""

from __future__ import annotations

import asyncio
import logging
import math
import os
import re
import secrets
import uuid
from typing import Protocol

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from openai import APITimeoutError
from pydantic import BaseModel, ConfigDict, Field

logger = logging.getLogger(__name__)
DEFAULT_MODEL = "gpt-6-luna"
DEFAULT_TIMEOUT_SECONDS = 20.0
SYSTEM_PROMPT = "당신은 프레시마켓 고객 상담 도우미입니다. 한국어로 세 문장 이내로 답합니다."


# ── [03a] 요청·응답 계약 ─────────────────────────────────────────────────────
class AskRequest(BaseModel):
    """호출하는 서버가 보내는 본문. 약속에 없는 필드는 받지 않습니다."""

    model_config = ConfigDict(extra="forbid")
    question: str = Field(..., min_length=1, max_length=2000, description="모델에게 물을 질문")


class AskResponse(BaseModel):
    answer: str = Field(..., description="모델이 만든 답")
    model: str = Field(..., description="답을 만든 모델 이름")
    request_id: str = Field(..., description="문의·로그 추적용 요청 번호")


class HealthResponse(BaseModel):
    status: str
    model: str
    auth_configured: bool
    model_key_configured: bool


# ── [06] 오류 계약 ───────────────────────────────────────────────────────────
class ErrorDetail(BaseModel):
    code: str = Field(..., description="프로그램이 분기할 때 쓰는 고정 문자열")
    message: str = Field(..., description="사람이 읽는 설명")
    request_id: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


class ApiError(Exception):
    """상태 코드와 오류 코드를 함께 들고 다니는 예외. 핸들러가 ErrorResponse로 바꿉니다."""

    def __init__(self, status_code: int, code: str, message: str, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.headers = headers or {}


# ── 답변 엔진: 실제 모델과 테스트 더블이 같은 모양을 가집니다 ──────────────────
class AnswerEngine(Protocol):
    model_name: str

    async def answer(self, question: str) -> str: ...


class OpenAIAnswerEngine:
    """실제 경로. ChatOpenAI가 OPENAI_API_KEY를 서버 환경변수에서 읽습니다."""

    def __init__(self, model_name: str = DEFAULT_MODEL, timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS):
        from langchain_openai import ChatOpenAI

        self.model_name = model_name
        # max_retries=0: 재시도는 이 서버가 아니라 호출하는 쪽 정책으로 둡니다(시간 제한이 흐려지지 않게).
        options = {"reasoning_effort": "none", "temperature": 0, "use_responses_api": False} if model_name == DEFAULT_MODEL else {}
        self._llm = ChatOpenAI(model=model_name, timeout=timeout_seconds, max_retries=0, **options)

    async def answer(self, question: str) -> str:
        reply = await self._llm.ainvoke([("system", SYSTEM_PROMPT), ("human", question)])
        content = reply.content
        if isinstance(content, str):
            return content
        # 응답이 블록 목록으로 올 때는 글자 블록만 이어 붙입니다.
        return "".join(block.get("text", "") for block in content if isinstance(block, dict))


class FakeAnswerEngine:
    """테스트 더블. 모델을 부르지 않고 정해 둔 답·지연·실패를 흉내 냅니다(실제 모델 답이 아닙니다)."""

    model_name = "fake-model"

    def __init__(self, reply: str = "미개봉 상품은 수령 후 7일 안에 반품할 수 있습니다.", delay_seconds: float = 0.0, fail: bool = False):
        self.reply = reply
        self.delay_seconds = delay_seconds
        self.fail = fail
        self.calls: list[str] = []

    async def answer(self, question: str) -> str:
        self.calls.append(question)
        if self.delay_seconds:
            await asyncio.sleep(self.delay_seconds)
        if self.fail:
            raise RuntimeError("모델 공급자 연결 실패(테스트 더블)")
        return self.reply


def create_app(
    engine: AnswerEngine | None = None,
    token: str | None = None,
    timeout_seconds: float | None = None,
) -> FastAPI:
    """앱 공장. 인자를 주지 않으면 환경변수(MODEL_API_TOKEN·OPENAI_API_KEY)를 읽습니다."""

    app = FastAPI(
        title="모델 서비스 API",
        version="1.0.0",
        description="질문 하나를 받아 답 하나를 돌려주는 서버 간 API입니다.",
    )
    app.state.engine = engine
    app.state.token = (token if token is not None else os.getenv("MODEL_API_TOKEN", "")).strip()
    setting = timeout_seconds if timeout_seconds is not None else os.getenv("MODEL_API_TIMEOUT_SECONDS", "")
    try:
        timeout = float(DEFAULT_TIMEOUT_SECONDS if setting == "" else setting)
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError
    except ValueError:
        raise ValueError("MODEL_API_TIMEOUT_SECONDS에는 0보다 큰 유한한 초 단위를 입력하세요.") from None
    app.state.timeout_seconds = timeout
    app.state.model_name = os.getenv("MODEL_API_MODEL", "").strip() or DEFAULT_MODEL
    bearer = HTTPBearer(auto_error=False, description="서버 간 토큰(MODEL_API_TOKEN)")

    def request_id_of(request: Request) -> str:
        return getattr(request.state, "request_id", "unknown")

    def error_json(request: Request, status_code: int, code: str, message: str, headers: dict[str, str] | None = None):
        body = ErrorResponse(error=ErrorDetail(code=code, message=message, request_id=request_id_of(request)))
        return JSONResponse(status_code=status_code, content=body.model_dump(), headers=headers)

    @app.middleware("http")
    async def attach_request_id(request: Request, call_next):
        # 호출하는 쪽이 보낸 번호가 있으면 그대로 쓰고, 없으면 새로 만듭니다. 양쪽 로그를 이 번호로 맞춥니다.
        incoming = request.headers.get("X-Request-Id", "")
        request.state.request_id = incoming if re.fullmatch(r"[A-Za-z0-9._-]{1,64}", incoming) else uuid.uuid4().hex[:12]
        response = await call_next(request)
        response.headers["X-Request-Id"] = request.state.request_id
        return response

    @app.exception_handler(ApiError)
    async def handle_api_error(request: Request, exc: ApiError):
        return error_json(request, exc.status_code, exc.code, exc.message, exc.headers)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        first = exc.errors()[0]
        where = ".".join(str(part) for part in first.get("loc", []) if part != "body") or "body"
        return error_json(request, 422, "invalid_request", f"{where}: {first.get('msg', '형식이 올바르지 않습니다.')}")

    # ── [06] 서버 간 인증 ────────────────────────────────────────────────────
    def require_service_token(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> None:
        expected = app.state.token
        if not expected:
            # 토큰을 설정하지 않은 서버는 누구에게도 열어 주지 않습니다(설정 실수로 무인증 공개되는 사고 방지).
            raise ApiError(503, "auth_not_configured", "서버에 MODEL_API_TOKEN이 설정되지 않았습니다.")
        if credentials is None or not secrets.compare_digest(credentials.credentials.encode(), expected.encode()):
            raise ApiError(401, "unauthorized", "유효한 서버 간 토큰이 필요합니다.", {"WWW-Authenticate": "Bearer"})

    def get_engine() -> AnswerEngine:
        if app.state.engine is None:
            if not os.getenv("OPENAI_API_KEY", "").strip():
                raise ApiError(503, "model_not_configured", "서버에 모델 키가 설정되지 않았습니다.")
            app.state.engine = OpenAIAnswerEngine(app.state.model_name, app.state.timeout_seconds)
        return app.state.engine

    error_docs = {
        401: {"model": ErrorResponse, "description": "토큰 없음 또는 불일치"},
        422: {"model": ErrorResponse, "description": "요청 본문 형식 오류"},
        502: {"model": ErrorResponse, "description": "모델 공급자 호출 실패"},
        503: {"model": ErrorResponse, "description": "서버 설정 누락"},
        504: {"model": ErrorResponse, "description": "모델 응답 시간 초과"},
    }

    # ── [03a] 엔드포인트 ─────────────────────────────────────────────────────
    @app.get("/health", response_model=HealthResponse, summary="서버 상태 확인")
    async def health() -> HealthResponse:
        engine_now = app.state.engine
        return HealthResponse(
            status="ok",
            model=engine_now.model_name if engine_now is not None else app.state.model_name,
            auth_configured=bool(app.state.token),
            model_key_configured=engine_now is not None or bool(os.getenv("OPENAI_API_KEY", "").strip()),
        )

    @app.post(
        "/api/ask",
        response_model=AskResponse,
        responses=error_docs,
        summary="질문 하나에 답 하나",
        dependencies=[Depends(require_service_token)],
    )
    async def ask(payload: AskRequest, request: Request) -> AskResponse:
        question = payload.question.strip()
        if not question:
            raise ApiError(422, "invalid_request", "question: 공백만 있는 질문은 받을 수 없습니다.")
        try:
            active_engine = get_engine()
            answer = await asyncio.wait_for(active_engine.answer(question), timeout=app.state.timeout_seconds)
            if not answer.strip():
                raise ValueError("모델에서 비어 있는 답변을 받았습니다.")
        except (asyncio.TimeoutError, APITimeoutError):
            logger.warning("model_timeout request_id=%s", request_id_of(request))
            raise ApiError(504, "model_timeout", f"모델이 {app.state.timeout_seconds:g}초 안에 답하지 못했습니다.") from None
        except ApiError:
            raise
        except Exception as exc:
            logger.warning("model_error request_id=%s type=%s", request_id_of(request), type(exc).__name__)
            # 공급자 오류 원문에는 내부 주소나 키 일부가 섞일 수 있어 호출하는 쪽에는 고정 문구만 돌려줍니다.
            raise ApiError(502, "model_error", "모델 호출에 실패했습니다. 잠시 뒤 다시 시도해 주세요.") from None
        return AskResponse(answer=answer, model=active_engine.model_name, request_id=request_id_of(request))

    return app


app = create_app()
