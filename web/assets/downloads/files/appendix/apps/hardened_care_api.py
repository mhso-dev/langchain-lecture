"""부록 A-05 · A-07 레퍼런스 서버: 상용 하드닝 FastAPI 백엔드 (hardened_care_api.py).

실습용 X-User-Id 평문 헤더를 대체하는 금융·엔터프라이즈 프로덕션 보호 계층:
1) Argon2id 스레드풀 해싱 + PyJWT(typ/fam/require 검증) + HttpOnly Refresh 패밀리 회전(재사용 감지 시 Access까지 즉시 폐기)
2) RBAC 역할 기반 인가(customer / auditor) 및 스레드·주문 소유권 격리(401 / 403 / 404)
3) 로그인 무차별 대입 RPM 제한 + 정산일(UTC) 기준 토큰·달러 하드 캡(429 + 동적 Retry-After) + 실측 usage 정산
4) CORSMiddleware 명시 Origin 정책 + 스트림 수신 바이트 상한(413) + 전 예외 RFC 9457(application/problem+json)
5) 단일 프로세스 Idempotency-Key 응답 재생(운영 시 DB Unique 결합) + SSE X-Accel-Buffering: no + OTel trace_id + /metrics
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import time
import uuid
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Literal

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Cookie, Depends, FastAPI, Header, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse, StreamingResponse
from opentelemetry.sdk.trace import TracerProvider
from prometheus_client import CollectorRegistry, Counter, generate_latest
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

_PROVIDER = TracerProvider()
_TRACER = _PROVIDER.get_tracer("freshmarket.hardened_api")

METRICS_REGISTRY = CollectorRegistry()
HTTP_REQUESTS_TOTAL = Counter(
    "care_http_requests_total",
    "Total HTTP requests by path and status",
    ["path", "status"],
    registry=METRICS_REGISTRY,
)
RATE_LIMIT_BLOCKS_TOTAL = Counter(
    "care_rate_limit_blocks_total",
    "Blocked requests due to RPM or token/USD budget hard cap",
    ["reason"],
    registry=METRICS_REGISTRY,
)

logger = logging.getLogger("hardened_care_api")
if not logger.handlers:
    logger.addHandler(logging.StreamHandler())
logger.setLevel(logging.INFO)

DEMO_JWT_SECRET = "hk-toss-v15-appendix-demo-only-hs256-secret-32b"  # noqa: S105
JWT_ALG = "HS256"
ACCESS_TTL_SEC = 900
REFRESH_TTL_SEC = 86400 * 7
MAX_PAYLOAD_BYTES = 16_384
TOKEN_USD_RATE = 0.0000006

ph = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=2)


def resolve_jwt_secret(demo_mode: bool) -> str:
    env_secret = os.environ.get("CARE_JWT_SECRET", "").strip()
    if env_secret:
        if len(env_secret.encode("utf-8")) < 32:
            raise RuntimeError("CARE_JWT_SECRET must be at least 32 bytes.")
        return env_secret
    if demo_mode or os.environ.get("CARE_DEMO_MODE") == "1":
        return DEMO_JWT_SECRET
    raise RuntimeError("운영 모드에서는 CARE_JWT_SECRET 환경변수가 필수입니다(실습 모드는 CARE_DEMO_MODE=1).")


class ProblemException(Exception):
    def __init__(
        self,
        status: int,
        problem_type: str,
        title: str,
        detail: str,
        headers: dict[str, str] | None = None,
        extensions: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(detail)
        self.status = status
        self.problem_type = problem_type
        self.title = title
        self.detail = detail
        self.headers = headers or {}
        self.extensions = extensions or {}


@dataclass
class UserRecord:
    user_id: str
    password_hash: str
    role: Literal["customer", "auditor"]
    daily_token_cap: int = 500
    daily_usd_cap: float = 0.01
    rpm_cap: int = 5


@dataclass
class RefreshRecord:
    jti: str
    family_id: str
    user_id: str
    expires_at: float
    used: bool = False


@dataclass
class SecurityState:
    jwt_secret: str
    users: dict[str, UserRecord] = field(default_factory=dict)
    refresh_store: dict[str, RefreshRecord] = field(default_factory=dict)
    revoked_families: set[str] = field(default_factory=set)
    rpm_windows: dict[str, deque[float]] = field(default_factory=dict)
    login_windows: dict[str, deque[float]] = field(default_factory=dict)
    tokens_used_by_day: dict[tuple[str, str], int] = field(default_factory=dict)
    usd_used_by_day: dict[tuple[str, str], float] = field(default_factory=dict)
    idempotency_cache: dict[str, tuple[str, int, dict[str, Any]]] = field(default_factory=dict)
    threads: dict[str, dict[str, Any]] = field(default_factory=dict)
    orders: dict[str, dict[str, Any]] = field(default_factory=dict)


def _utc_day_and_reset_seconds() -> tuple[str, int]:
    now_dt = datetime.now(timezone.utc)
    next_midnight = (now_dt + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return now_dt.strftime("%Y-%m-%d"), max(1, int((next_midnight - now_dt).total_seconds()))


def build_default_state(jwt_secret: str, seed_demo_users: bool = True) -> SecurityState:
    st = SecurityState(jwt_secret=jwt_secret)
    if seed_demo_users:
        st.users["user_alice"] = UserRecord("user_alice", ph.hash("AliceSafe#2027!"), "customer", daily_token_cap=500, daily_usd_cap=0.0003, rpm_cap=4)
        st.users["user_bob"] = UserRecord("user_bob", ph.hash("BobSafe#2027!"), "customer", daily_token_cap=500, daily_usd_cap=0.0003, rpm_cap=4)
        st.users["auditor_kim"] = UserRecord("auditor_kim", ph.hash("AuditSafe#2027!"), "auditor", daily_token_cap=5_000, daily_usd_cap=0.05, rpm_cap=20)
        st.threads["th_alice_01"] = {"thread_id": "th_alice_01", "owner_id": "user_alice", "summary": "프레시패스 P100 새벽배송 보냉백 회수 문의"}
        st.orders["ORD-101"] = {"order_id": "ORD-101", "owner_id": "user_alice", "max_refundable_krw": 28_500}
        st.orders["ORD-102"] = {"order_id": "ORD-102", "owner_id": "user_bob", "max_refundable_krw": 64_000}
    return st


def _problem_response(request: Request, status: int, ptype: str, title: str, detail: str, headers: dict[str, str] | None = None, ext: dict[str, Any] | None = None) -> JSONResponse:
    body = {
        "type": ptype,
        "title": title,
        "status": status,
        "detail": detail,
        "instance": request.url.path,
        "request_id": getattr(request.state, "request_id", ""),
        "trace_id": getattr(request.state, "trace_id", ""),
        **(ext or {}),
    }
    return JSONResponse(status_code=status, content=body, headers=headers or {}, media_type="application/problem+json")


def create_hardened_app(*, demo_mode: bool = True) -> FastAPI:
    secret = resolve_jwt_secret(demo_mode=demo_mode)
    application = FastAPI(title="FreshMarket x TossPay Hardened Care API", version="15.1.0")
    application.state.sec = build_default_state(jwt_secret=secret, seed_demo_users=demo_mode or os.environ.get("CARE_DEMO_MODE") == "1")

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["https://care.freshmarket.kr", "http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-Id"],
        expose_headers=["X-Request-Id", "X-Trace-Id", "Retry-After", "X-Idempotent-Replayed"],
    )

    @application.middleware("http")
    async def observability_and_payload_guard(request: Request, call_next):
        req_id = request.headers.get("X-Request-Id") or f"req_{uuid.uuid4().hex[:10]}"
        request.state.request_id = req_id
        with _TRACER.start_as_current_span(f"{request.method} {request.url.path}") as span:
            trace_id_hex = format(span.get_span_context().trace_id, "032x")
            request.state.trace_id = trace_id_hex

            cl = request.headers.get("content-length")
            if cl is not None:
                try:
                    cl_int = int(cl)
                    if cl_int < 0:
                        raise ValueError("negative content-length")
                except ValueError:
                    resp = _problem_response(request, 400, "https://api.freshmarket.kr/problems/invalid-content-length", "Invalid Content-Length", "Content-Length 헤더 형식이 올바르지 않습니다.")
                    resp.headers["X-Request-Id"], resp.headers["X-Trace-Id"] = req_id, trace_id_hex
                    return resp
                if cl_int > MAX_PAYLOAD_BYTES:
                    resp = _problem_response(request, 413, "https://api.freshmarket.kr/problems/payload-too-large", "Payload Too Large", f"요청 본문이 허용 상한({MAX_PAYLOAD_BYTES} bytes)을 초과했습니다.")
                    resp.headers["X-Request-Id"], resp.headers["X-Trace-Id"] = req_id, trace_id_hex
                    return resp

            # Content-Length가 없는 청크 전송(Transfer-Encoding: chunked)까지 실제 수신 바이트 누적으로 방어
            if request.method in {"POST", "PUT", "PATCH"}:
                buf = bytearray()
                too_large = False
                async for chunk in request.stream():
                    buf.extend(chunk)
                    if len(buf) > MAX_PAYLOAD_BYTES:
                        too_large = True
                        break
                if too_large:
                    resp = _problem_response(request, 413, "https://api.freshmarket.kr/problems/payload-too-large", "Payload Too Large", f"스트리밍 요청 본문이 허용 상한({MAX_PAYLOAD_BYTES} bytes)을 초과했습니다.")
                    resp.headers["X-Request-Id"], resp.headers["X-Trace-Id"] = req_id, trace_id_hex
                    return resp
                request._body = bytes(buf)

            resp = await call_next(request)
            resp.headers["X-Request-Id"] = req_id
            resp.headers["X-Trace-Id"] = trace_id_hex
            HTTP_REQUESTS_TOTAL.labels(path=request.url.path, status=str(resp.status_code)).inc()
            logger.info(json.dumps({"event": "http_access", "request_id": req_id, "trace_id": trace_id_hex, "method": request.method, "path": request.url.path, "status": resp.status_code}, ensure_ascii=False))
            return resp

    @application.exception_handler(ProblemException)
    async def handle_problem(request: Request, exc: ProblemException) -> JSONResponse:
        return _problem_response(request, exc.status, exc.problem_type, exc.title, exc.detail, exc.headers, exc.extensions)

    @application.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        return _problem_response(request, 422, "https://api.freshmarket.kr/problems/validation-error", "Request Validation Failed", "요청 필드 형식 또는 값 범위가 유효하지 않습니다.", ext={"errors": exc.errors()})

    @application.exception_handler(StarletteHTTPException)
    async def handle_http_exc(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        return _problem_response(request, exc.status_code, f"https://api.freshmarket.kr/problems/http-{exc.status_code}", "HTTP Error", str(exc.detail))

    application.include_router(router)
    return application


router = APIRouter()


class LoginRequest(BaseModel):
    user_id: str
    password: str


class ChatRequest(BaseModel):
    thread_id: str
    message: str = Field(min_length=1, max_length=2000)
    max_output_tokens: int = Field(default=180, ge=16, le=2000)


class RefundRequest(BaseModel):
    order_id: str
    amount_krw: int = Field(gt=0, le=1_000_000)
    reason: str


def _issue_access_token(sec: SecurityState, user: UserRecord, family_id: str) -> str:
    now = int(time.time())
    payload = {"typ": "access", "sub": user.user_id, "role": user.role, "fam": family_id, "iat": now, "exp": now + ACCESS_TTL_SEC, "jti": f"acc_{uuid.uuid4().hex[:12]}"}
    return jwt.encode(payload, sec.jwt_secret, algorithm=JWT_ALG)


def _issue_refresh_cookie(sec: SecurityState, user: UserRecord, family_id: str | None = None) -> tuple[str, str]:
    fam = family_id or f"fam_{uuid.uuid4().hex[:10]}"
    jti = f"ref_{uuid.uuid4().hex[:14]}"
    exp = time.time() + REFRESH_TTL_SEC
    sec.refresh_store[jti] = RefreshRecord(jti=jti, family_id=fam, user_id=user.user_id, expires_at=exp)
    tok = jwt.encode({"typ": "refresh", "sub": user.user_id, "jti": jti, "fam": fam, "exp": int(exp)}, sec.jwt_secret, algorithm=JWT_ALG)
    return tok, fam


async def get_current_principal(request: Request, authorization: str | None = Header(default=None)) -> dict[str, str]:
    sec: SecurityState = request.app.state.sec
    if not authorization or not authorization.startswith("Bearer "):
        raise ProblemException(401, "https://api.freshmarket.kr/problems/missing-bearer-token", "Authentication Required", "Authorization: Bearer <JWT> 헤더가 필요합니다(X-User-Id 평문 헤더는 허용되지 않습니다).", headers={"WWW-Authenticate": "Bearer"})
    raw_token = authorization.removeprefix("Bearer ").strip()
    try:
        claims = jwt.decode(raw_token, sec.jwt_secret, algorithms=[JWT_ALG], options={"require": ["typ", "sub", "role", "fam", "exp", "jti"]})
    except jwt.ExpiredSignatureError as exc:
        raise ProblemException(401, "https://api.freshmarket.kr/problems/token-expired", "Access Token Expired", "액세스 토큰이 만료되었습니다. /auth/refresh 엔드포인트로 갱신하세요.", headers={"WWW-Authenticate": 'Bearer error="invalid_token"'}) from exc
    except jwt.PyJWTError as exc:
        raise ProblemException(401, "https://api.freshmarket.kr/problems/invalid-token", "Invalid Access Token", "서명·필수 클레임이 위조되었거나 형식이 잘못된 JWT입니다.", headers={"WWW-Authenticate": 'Bearer error="invalid_token"'}) from exc

    if claims.get("typ") != "access":
        raise ProblemException(401, "https://api.freshmarket.kr/problems/wrong-token-type", "Access Token Required", "Refresh 토큰은 Bearer API 호출에 사용할 수 없습니다.")
    if str(claims["fam"]) in sec.revoked_families:
        raise ProblemException(401, "https://api.freshmarket.kr/problems/revoked-session", "Session Family Revoked", "리프레시 재사용 탈취가 감지되어 해당 세션 패밀리의 모든 토큰이 즉시 무효화되었습니다.")
    if str(claims["sub"]) not in sec.users:
        raise ProblemException(401, "https://api.freshmarket.kr/problems/unknown-principal", "Unknown Principal", "존재하지 않는 사용자입니다.")
    return {"user_id": str(claims["sub"]), "role": str(claims["role"]), "fam": str(claims["fam"])}


def _estimate_server_tokens(message: str, max_output_tokens: int) -> int:
    # 클라이언트 주장에 의존하지 않고 서버가 직접 입력 길이 + 예약 최대 출력을 합산해 선점 검사
    return max(32, len(message.encode("utf-8")) // 3 + max_output_tokens)


def reserve_rate_and_budget_quota(sec: SecurityState, user: UserRecord, reserved_tokens: int) -> tuple[str, int]:
    now = time.time()
    win = sec.rpm_windows.setdefault(user.user_id, deque())
    while win and now - win[0] >= 60.0:
        win.popleft()
    if len(win) >= user.rpm_cap:
        RATE_LIMIT_BLOCKS_TOTAL.labels(reason="rpm_exceeded").inc()
        retry_sec = max(1, int(60.0 - (now - win[0])))
        raise ProblemException(429, "https://api.freshmarket.kr/problems/rate-limit-exceeded", "Rate Limit Exceeded", f"분당 허용 요청 수({user.rpm_cap} RPM)를 초과했습니다.", headers={"Retry-After": str(retry_sec)}, extensions={"limit_rpm": user.rpm_cap})

    day_key, reset_sec = _utc_day_and_reset_seconds()
    bucket = (user.user_id, day_key)
    used_tok = sec.tokens_used_by_day.get(bucket, 0)
    used_usd = sec.usd_used_by_day.get(bucket, 0.0)
    est_usd = round(reserved_tokens * TOKEN_USD_RATE, 6)

    if used_tok + reserved_tokens > user.daily_token_cap or used_usd + est_usd > user.daily_usd_cap:
        RATE_LIMIT_BLOCKS_TOTAL.labels(reason="daily_budget_exceeded").inc()
        raise ProblemException(
            429,
            "https://api.freshmarket.kr/problems/quota-exceeded",
            "Daily Token or USD Budget Exceeded",
            f"정산일({day_key} UTC) 일일 토큰({user.daily_token_cap}) 또는 달러(${user.daily_usd_cap}) 상한에 도달해 호출을 차단했습니다.",
            headers={"Retry-After": str(reset_sec)},
            extensions={"settlement_date": day_key, "tokens_used": used_tok, "daily_token_cap": user.daily_token_cap, "usd_used": used_usd, "daily_usd_cap": user.daily_usd_cap},
        )
    win.append(now)
    sec.tokens_used_by_day[bucket] = used_tok + reserved_tokens
    sec.usd_used_by_day[bucket] = round((used_tok + reserved_tokens) * TOKEN_USD_RATE, 6)
    return day_key, reserved_tokens


def settle_actual_usage(sec: SecurityState, user_id: str, day_key: str, reserved_tokens: int, actual_tokens: int) -> dict[str, Any]:
    bucket = (user_id, day_key)
    adjusted = max(0, sec.tokens_used_by_day.get(bucket, 0) - reserved_tokens + actual_tokens)
    sec.tokens_used_by_day[bucket] = adjusted
    sec.usd_used_by_day[bucket] = round(adjusted * TOKEN_USD_RATE, 6)
    return {"settlement_date": day_key, "tokens_used": adjusted, "usd_used": sec.usd_used_by_day[bucket]}


@router.post("/auth/login")
async def login(body: LoginRequest, request: Request, response: Response):
    sec: SecurityState = request.app.state.sec
    now = time.time()
    lwin = sec.login_windows.setdefault(body.user_id, deque())
    while lwin and now - lwin[0] >= 60.0:
        lwin.popleft()
    if len(lwin) >= 8:
        RATE_LIMIT_BLOCKS_TOTAL.labels(reason="login_throttled").inc()
        raise ProblemException(429, "https://api.freshmarket.kr/problems/login-rate-limit", "Too Many Login Attempts", "로그인 시도가 너무 많습니다. 잠시 후 다시 시도하세요.", headers={"Retry-After": "60"})
    lwin.append(now)

    user = sec.users.get(body.user_id)
    if not user:
        raise ProblemException(401, "https://api.freshmarket.kr/problems/invalid-credentials", "Invalid Credentials", "아이디 또는 비밀번호가 일치하지 않습니다.")
    try:
        await asyncio.to_thread(ph.verify, user.password_hash, body.password)
    except VerifyMismatchError as exc:
        raise ProblemException(401, "https://api.freshmarket.kr/problems/invalid-credentials", "Invalid Credentials", "아이디 또는 비밀번호가 일치하지 않습니다.") from exc

    refresh_jwt, fam = _issue_refresh_cookie(sec, user)
    access_jwt = _issue_access_token(sec, user, family_id=fam)
    response.set_cookie(key="refresh_token", value=refresh_jwt, httponly=True, secure=True, samesite="lax", path="/auth/refresh", max_age=REFRESH_TTL_SEC)
    return {"access_token": access_jwt, "token_type": "bearer", "role": user.role, "expires_in": ACCESS_TTL_SEC}


@router.post("/auth/refresh")
async def refresh_session(request: Request, response: Response, refresh_token: str | None = Cookie(default=None)):
    sec: SecurityState = request.app.state.sec
    if not refresh_token:
        raise ProblemException(401, "https://api.freshmarket.kr/problems/missing-refresh-cookie", "Refresh Cookie Missing", "HttpOnly refresh_token 쿠키가 없습니다.")
    try:
        claims = jwt.decode(refresh_token, sec.jwt_secret, algorithms=[JWT_ALG], options={"require": ["typ", "sub", "jti", "fam", "exp"]})
    except jwt.PyJWTError as exc:
        raise ProblemException(401, "https://api.freshmarket.kr/problems/invalid-refresh-token", "Invalid Refresh Token", "유효하지 않은 리프레시 토큰입니다.") from exc

    if claims.get("typ") != "refresh":
        raise ProblemException(401, "https://api.freshmarket.kr/problems/wrong-token-type", "Refresh Token Required", "Access 토큰은 리프레시 쿠키로 사용할 수 없습니다.")

    jti, fam = str(claims["jti"]), str(claims["fam"])
    rec = sec.refresh_store.get(jti)
    if not rec or fam in sec.revoked_families:
        raise ProblemException(401, "https://api.freshmarket.kr/problems/revoked-session", "Session Family Revoked", "폐기된 세션 패밀리입니다. 다시 로그인하세요.")
    if rec.used:
        sec.revoked_families.add(fam)
        raise ProblemException(401, "https://api.freshmarket.kr/problems/refresh-reuse-detected", "Refresh Token Reuse Detected", "리프레시 토큰 재사용이 감지되어 Access·Refresh 패밀리 전체를 즉시 폐기했습니다.")

    rec.used = True
    user = sec.users[rec.user_id]
    new_refresh, _ = _issue_refresh_cookie(sec, user, family_id=fam)
    new_access = _issue_access_token(sec, user, family_id=fam)
    response.set_cookie("refresh_token", new_refresh, httponly=True, secure=True, samesite="lax", path="/auth/refresh", max_age=REFRESH_TTL_SEC)
    return {"access_token": new_access, "token_type": "bearer", "rotated_family": fam}


def _verify_thread_access(sec: SecurityState, thread_id: str, principal: dict[str, str]) -> dict[str, Any]:
    th = sec.threads.get(thread_id)
    if not th:
        raise ProblemException(404, "https://api.freshmarket.kr/problems/thread-not-found", "Thread Not Found", f"스레드({thread_id})가 존재하지 않습니다.")
    if th["owner_id"] != principal["user_id"] and principal["role"] != "auditor":
        raise ProblemException(403, "https://api.freshmarket.kr/problems/forbidden-thread", "Forbidden", "타 사용자의 상담 스레드에는 접근할 수 없습니다.")
    return th


@router.get("/api/threads/{thread_id}")
async def get_thread(thread_id: str, request: Request, principal: dict[str, str] = Depends(get_current_principal)):
    th = _verify_thread_access(request.app.state.sec, thread_id, principal)
    return {**th, "viewer": principal["user_id"], "viewer_role": principal["role"]}


@router.get("/api/audit/finops")
async def get_finops_ledger(request: Request, principal: dict[str, str] = Depends(get_current_principal)):
    if principal["role"] != "auditor":
        raise ProblemException(403, "https://api.freshmarket.kr/problems/auditor-role-required", "Auditor Role Required", "감사자(auditor) 권한이 필요한 엔드포인트입니다.")
    sec: SecurityState = request.app.state.sec
    return {
        "tokens_used": {f"{u}@{d}": v for (u, d), v in sec.tokens_used_by_day.items()},
        "usd_used": {f"{u}@{d}": v for (u, d), v in sec.usd_used_by_day.items()},
        "revoked_families": sorted(sec.revoked_families),
    }


@router.post("/api/refunds")
async def request_idempotent_refund(
    body: RefundRequest,
    request: Request,
    response: Response,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    principal: dict[str, str] = Depends(get_current_principal),
):
    if not idempotency_key:
        raise ProblemException(400, "https://api.freshmarket.kr/problems/missing-idempotency-key", "Idempotency-Key Required", "결제·환불 변경 요청에는 Idempotency-Key 헤더가 필수입니다.")
    sec: SecurityState = request.app.state.sec
    order = sec.orders.get(body.order_id)
    if not order:
        raise ProblemException(404, "https://api.freshmarket.kr/problems/order-not-found", "Order Not Found", f"주문({body.order_id})이 존재하지 않습니다.")
    if order["owner_id"] != principal["user_id"]:
        raise ProblemException(403, "https://api.freshmarket.kr/problems/forbidden-order", "Forbidden Order", "본인 소유 주문만 환불을 요청할 수 있습니다.")
    if body.amount_krw > order["max_refundable_krw"]:
        raise ProblemException(422, "https://api.freshmarket.kr/problems/refund-exceeds-order", "Refund Exceeds Order Amount", f"환불 요청액이 주문 가능 상한({order['max_refundable_krw']}원)을 초과합니다.")

    scoped_key = f"{principal['user_id']}:{idempotency_key}"
    payload_hash = hashlib.sha256(body.model_dump_json().encode("utf-8")).hexdigest()

    if scoped_key in sec.idempotency_cache:
        saved_hash, _, saved_payload = sec.idempotency_cache[scoped_key]
        if saved_hash != payload_hash:
            raise ProblemException(422, "https://api.freshmarket.kr/problems/idempotency-payload-mismatch", "Idempotency Key Conflict", "동일한 Idempotency-Key로 서로 다른 환불 금액·주문을 요청할 수 없습니다.")
        response.headers["X-Idempotent-Replayed"] = "true"
        return saved_payload

    result = {"refund_tx_id": f"rf_{uuid.uuid4().hex[:10]}", "order_id": body.order_id, "amount_krw": body.amount_krw, "actor": principal["user_id"], "status": "APPROVED_ONCE"}
    sec.idempotency_cache[scoped_key] = (payload_hash, 200, result)
    response.headers["X-Idempotent-Replayed"] = "false"
    return result


@router.post("/api/chat/stream")
async def chat_stream(body: ChatRequest, request: Request, principal: dict[str, str] = Depends(get_current_principal)):
    sec: SecurityState = request.app.state.sec
    _verify_thread_access(sec, body.thread_id, principal)
    user = sec.users[principal["user_id"]]
    reserved = _estimate_server_tokens(body.message, body.max_output_tokens)
    day_key, _ = reserve_rate_and_budget_quota(sec, user, reserved)

    async def gen():
        for chunk in ["[AI 상담 안내] ", f"{user.user_id}님 요청(", body.message[:30], ")을 안전하게 접수했습니다."]:
            await asyncio.sleep(0.005)
            yield f"data: {json.dumps({'type': 'token', 'text': chunk}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'type': 'done', 'settlement_date': day_key, 'tokens_reserved': reserved}, ensure_ascii=False)}\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@router.get("/metrics")
async def prometheus_metrics():
    return PlainTextResponse(generate_latest(METRICS_REGISTRY).decode("utf-8"), media_type="text/plain; version=0.0.4")


app = create_hardened_app(demo_mode=os.environ.get("CARE_DEMO_MODE", "1") == "1")
