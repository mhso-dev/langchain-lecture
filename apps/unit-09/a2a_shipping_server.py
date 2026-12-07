"""Unit 09-04b 강사용 A2A 배송 에이전트 서버 (a2a-sdk 1.4.0 · FastAPI · DB 없음 · API 키 없음)

다른 팀(물류팀)이 따로 배포한 "배송 조회 에이전트"라고 생각하세요. 우리 고객행복 에이전트는
이 서버의 코드를 import하지 않고, 오직 A2A 표준(HTTP + JSON-RPC)으로만 대화합니다.

  1) GET  /.well-known/agent-card.json  → 능력 명세서(Agent Card) 발견
  2) POST /a2a (JSON-RPC SendMessage)   → Task 생성 → WORKING → Artifact(결과물) → COMPLETED

실행 (터미널 1):
    uv run uvicorn a2a_shipping_server:app --app-dir apps/unit-09 --port 9999
확인 (터미널 2):
    curl http://127.0.0.1:9999/.well-known/agent-card.json
"""

from __future__ import annotations

import os
import re

os.environ.setdefault("OTEL_INSTRUMENTATION_A2A_SDK_ENABLED", "false")

from a2a.helpers import new_task, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import add_a2a_routes_to_fastapi, create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill, TaskState
from fastapi import FastAPI

# 카드에 적힐 공개 주소. 노트북의 ASGI 인프로세스 호출에서도 이 주소를 그대로 씁니다.
PUBLIC_URL = os.getenv("A2A_SHIPPING_PUBLIC_URL", "http://127.0.0.1:9999")

# 물류팀 내부 배송 원장(데모용 인메모리 데이터). 실제로는 WMS·택배사 API를 조회합니다.
SHIPMENTS: dict[str, dict[str, str]] = {
    "ORD-2026-1001": {"item": "콜드브루 커피세트", "carrier": "프레시 새벽배송", "status": "배송중", "eta": "내일 오전 7시 전"},
    "ORD-2026-1002": {"item": "유기농 샐러드 박스", "carrier": "프레시 새벽배송", "status": "배송완료", "eta": "오늘 오전 6시 12분 도착"},
    "ORD-2026-1003": {"item": "냉동 밀키트 3종", "carrier": "제휴 택배", "status": "출고대기", "eta": "모레 도착 예정"},
}


def lookup_shipment(text: str) -> str:
    """요청 문장에서 주문번호를 찾아 배송 상태 한 줄을 만듭니다."""
    match = re.search(r"ORD-\d{4}-\d{4}", text.upper())
    if match is None:
        return "주문번호(ORD-YYYY-NNNN)를 찾지 못했습니다. 주문번호를 함께 보내 주세요."
    row = SHIPMENTS.get(match.group(0))
    if row is None:
        return f"{match.group(0)}: 배송 원장에 없는 주문번호입니다."
    return f"{match.group(0)} · {row['item']} · {row['carrier']} · {row['status']} · {row['eta']}"


class ShippingExecutor(AgentExecutor):
    """A2A 요청 1건을 처리하는 실행기. 여기만 바꾸면 LangGraph 에이전트도 꽂을 수 있습니다."""

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        question = context.get_user_input()
        # ⚠️ 새 요청이면 '첫 이벤트는 반드시 Task'여야 합니다(없으면 클라이언트가 InvalidAgentResponseError).
        if context.current_task is None:
            await event_queue.enqueue_event(
                new_task(context.task_id, context.context_id, TaskState.TASK_STATE_SUBMITTED, history=[context.message])
            )
        updater = TaskUpdater(event_queue, context.task_id, context.context_id)
        await updater.start_work()  # 상태: WORKING
        await updater.add_artifact([new_text_part(lookup_shipment(question))], name="shipping-status")
        await updater.complete()  # 상태: COMPLETED

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        # 취소·인증·재시도 멱등성은 이번 강의 범위 밖입니다(HelloWorld 샘플과 같은 경계).
        raise NotImplementedError("이 데모 서버는 작업 취소를 지원하지 않습니다.")


agent_card = AgentCard(
    name="freshmarket-shipping-agent",
    description="프레시마켓 물류팀 배송 조회 에이전트: 주문번호로 배송 상태와 도착 예정 시각을 알려 줍니다.",
    version="1.0.0",
    supported_interfaces=[AgentInterface(url=f"{PUBLIC_URL}/a2a", protocol_binding="JSONRPC", protocol_version="1.0")],
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    skills=[
        AgentSkill(
            id="track-shipment",
            name="배송 조회",
            description="주문번호(ORD-YYYY-NNNN)로 택배사·배송 상태·도착 예정 시각을 조회합니다.",
            tags=["shipping", "freshmarket"],
            examples=["ORD-2026-1001 배송 어디쯤인가요?"],
        )
    ],
)

request_handler = DefaultRequestHandler(
    agent_executor=ShippingExecutor(), task_store=InMemoryTaskStore(), agent_card=agent_card
)

app = FastAPI(title="FreshMarket Shipping A2A Agent")
# ⚠️ create_*_routes는 list[Route]를 돌려주므로 app.include_router(...)가 아니라 이 함수로 붙입니다.
add_a2a_routes_to_fastapi(
    app,
    agent_card_routes=create_agent_card_routes(agent_card),
    jsonrpc_routes=create_jsonrpc_routes(request_handler, rpc_url="/a2a"),
)
