"""Unit 09-04b 실습 앱: 사내 A2A 에이전트 디렉터리 & 위임 콘솔 (DB 없음 · API 키 없음)

실행: uv run streamlit run apps/unit-09/02_a2a_agent_directory.py
- 기본: 같은 프로세스 안의 배송 에이전트(a2a_shipping_server.app)를 httpx.ASGITransport로 호출 → 서버 없이 바로 동작
- [라이브 서버] 선택: 다른 터미널에서 먼저 실행한 서버(http://127.0.0.1:9999)를 실제 HTTP로 호출
    uv run uvicorn a2a_shipping_server:app --app-dir apps/unit-09 --port 9999
- [⚡ 서버 장애 시뮬레이션]: 연결 실패를 일부러 일으켜 오류 배너가 깔끔하게 뜨는지 확인
"""

import asyncio
import os
import sys
from pathlib import Path

import httpx
import streamlit as st

os.environ.setdefault("OTEL_INSTRUMENTATION_A2A_SDK_ENABLED", "false")

from a2a.client import A2ACardResolver, ClientConfig, ClientFactory
from a2a.helpers import get_stream_response_text, new_text_message
from a2a.types import Role, SendMessageRequest, TaskState

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2a_shipping_server as shipping  # noqa: E402  (같은 폴더의 강사용 서버 scaffold)

LIVE_URL = "http://127.0.0.1:9999"


def make_http(mode: str, simulate_down: bool) -> tuple[httpx.AsyncClient, str]:
    """연결 방식에 맞는 httpx 클라이언트와 기준 주소를 만듭니다."""
    if simulate_down:  # 서버가 꺼진 상황: 모든 요청이 연결 오류로 끝나는 가짜 전송 계층
        def refuse(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("배송 에이전트 서버에 연결할 수 없습니다 (시뮬레이션)", request=request)
        return httpx.AsyncClient(transport=httpx.MockTransport(refuse)), LIVE_URL
    if mode.startswith("라이브"):
        return httpx.AsyncClient(timeout=5.0), LIVE_URL
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=shipping.app), base_url=shipping.PUBLIC_URL), shipping.PUBLIC_URL


async def discover(mode: str, simulate_down: bool):
    http, base = make_http(mode, simulate_down)
    async with http:
        return await A2ACardResolver(http, base).get_agent_card()


async def delegate(mode: str, simulate_down: bool, text: str) -> tuple[list[str], str]:
    """카드 발견 → 스트리밍 위임 → (이벤트 타임라인, 결과물 텍스트)를 돌려줍니다."""
    http, base = make_http(mode, simulate_down)
    timeline, artifact = [], ""
    async with http:
        card = await A2ACardResolver(http, base).get_agent_card()
        client = ClientFactory(ClientConfig(httpx_client=http, streaming=True)).create(card)
        request = SendMessageRequest(message=new_text_message(text, role=Role.ROLE_USER))
        async for event in client.send_message(request):
            kind = event.WhichOneof("payload")
            if kind == "task":
                timeline.append(f"📨 task 생성 · id={event.task.id[:8]}… · {TaskState.Name(event.task.status.state)}")
            elif kind == "status_update":
                timeline.append(f"🔄 status_update · {TaskState.Name(event.status_update.status.state)}")
            elif kind == "artifact_update":
                artifact = get_stream_response_text(event)
                timeline.append(f"📦 artifact_update · {event.artifact_update.artifact.name}")
    return timeline, artifact


st.set_page_config(page_title="A2A 에이전트 디렉터리", page_icon="📡")
st.title("📡 사내 A2A 에이전트 디렉터리 & 위임 콘솔")
st.caption("다른 팀이 배포한 에이전트를 Agent Card로 발견하고, A2A 표준 메시지로 작업을 맡깁니다.")

mode = st.sidebar.radio("연결 방식", ["인프로세스 ASGI (기본 · 서버 불필요)", f"라이브 서버 ({LIVE_URL})"], key="mode")
simulate_down = st.sidebar.toggle("⚡ 서버 장애 시뮬레이션", key="down")
st.sidebar.code("uv run uvicorn a2a_shipping_server:app \\\n  --app-dir apps/unit-09 --port 9999", language="bash")

try:
    card = asyncio.run(discover(mode, simulate_down))
    st.session_state.last_card = card  # 마지막으로 발견한 카드를 기억(디렉터리 캐시)
except Exception as err:  # 카드 발견 실패: 화면은 살아 있고 원인만 배너로 보여 줍니다
    st.error(f"🚨 에이전트 카드를 가져오지 못했습니다 · {type(err).__name__}: {str(err)[:160]}")
    card = st.session_state.get("last_card")
    if card is None:
        st.stop()
    st.warning("마지막으로 발견한 카드(캐시)를 보여 줍니다. [위임]을 눌러 장애가 어떻게 보이는지 확인해 보세요.")

with st.container(border=True):
    st.subheader(f"🤖 {card.name}  ·  v{card.version}")
    st.write(card.description)
    col1, col2 = st.columns(2)
    col1.markdown("**입력 모드** · " + ", ".join(card.default_input_modes))
    col2.markdown("**출력 모드** · " + ", ".join(card.default_output_modes))
    st.markdown(f"**접속 주소** · `{card.supported_interfaces[0].url}` ({card.supported_interfaces[0].protocol_binding})")
    for skill in card.skills:
        st.info(f"🛠️ 스킬 `{skill.id}` · {skill.name} — {skill.description}")

order_id = st.selectbox("주문번호", sorted(shipping.SHIPMENTS), key="order")
question = st.text_input("위임할 요청", value=f"{order_id} 배송 어디쯤인가요?")
if st.button("📡 원격 배송 에이전트에 작업 위임", key="delegate", type="primary"):
    try:
        timeline, artifact = asyncio.run(delegate(mode, simulate_down, question))
        for line in timeline:
            st.write(line)
        st.success(f"결과물(Artifact): {artifact}")
    except Exception as err:
        st.error(f"🚨 위임 실패 · {type(err).__name__}: {str(err)[:160]}")
