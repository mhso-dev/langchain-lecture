"""Unit 10B · Deep Agent 하네스 스튜디오 — 할 일 체크리스트(⬜/🔄/✅) + 3버튼 HITL 승인 데스크 + SHA-256 무결성 배지

실행: uv run streamlit run apps/unit-10b/01_deep_agent_streamlit_studio.py
- .env의 OPENAI_API_KEY로 gpt-6-luna를 호출합니다.
10B-03 노트북의 create_deep_agent(interrupt_on=...) · TodoListMiddleware를 화면으로 옮긴 것입니다.
"""

from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path

import streamlit as st
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain.agents.middleware import TodoListMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from langchain_lecture import load_course_env

load_course_env()
st.set_page_config(page_title="Deep Agent 하네스 스튜디오", page_icon="🧭", layout="wide")

POLICY = '{\n  "club_name": "주말 독서·러닝 동아리",\n  "max_auto_transfer_krw": 50000\n}\n'
ORIG_BYTES = POLICY.encode("utf-8")
ORIG_SHA256 = hashlib.sha256(ORIG_BYTES).hexdigest()
ICON = {"pending": "⬜", "in_progress": "🔄", "completed": "✅"}

if not os.getenv("OPENAI_API_KEY", "").strip():
    st.error("저장소 루트의 .env에 OPENAI_API_KEY를 지정한 뒤 앱을 다시 실행하세요.")
    st.stop()


def build_agent():
    """세션마다 독립된 임시 폴더에 정책 파일을 준비합니다."""
    ws = Path(tempfile.mkdtemp(prefix="u10b_studio_"))
    (ws / "club_budget_policy.json").write_bytes(ORIG_BYTES)
    model = init_chat_model("openai:gpt-6-luna", reasoning_effort="none", temperature=0)
    agent = create_deep_agent(
        model=model,
        middleware=[TodoListMiddleware()],
        checkpointer=InMemorySaver(),
        backend=FilesystemBackend(root_dir=ws, virtual_mode=True),
        interrupt_on={"edit_file": {"allowed_decisions": ["approve", "edit", "reject"]}},
        system_prompt=(
            "write_todos로 3단계 계획을 세우고 진행할 때마다 상태를 갱신하세요. "
            "/club_budget_policy.json을 읽고 edit_file로 한 번만 수정하세요. old_string과 new_string에는 숫자만 넣으세요. 거절되면 재시도하지 말고 결과를 보고하세요."
        ),
    )
    return agent, ws


with st.sidebar:
    st.header("🧭 할 일 체크리스트 & 제어")
    st.caption("gpt-6-luna로 계획을 세우고 파일 변경을 요청합니다.")
    todo_box = st.empty()
    st.divider()
    preset_patch = st.button(
        "🚀 고위험 한도 상향 패치 요청 (50,000 → 80,000원)",
        key="btn_request_patch",
        width="stretch",
    )
    if st.button("🔄 새 세션", key="btn_new_session", width="stretch"):
        st.session_state.clear()
        st.rerun()

if "agent" not in st.session_state:
    agent, ws = build_agent()
    st.session_state.update(
        agent=agent,
        ws=ws,
        chat=[],
        pending=None,
        todos=[],
        thread=0,
        last_decision=None,
        orig_sha256=ORIG_SHA256,
        orig_bytes_len=len(ORIG_BYTES),
    )

agent = st.session_state.agent
policy_path: Path = st.session_state.ws / "club_budget_policy.json"


def cfg() -> dict:
    return {"configurable": {"thread_id": f"studio-{st.session_state.thread}"}}


def render_todos() -> None:
    lines = [f"{ICON.get(t['status'], '⬜')} {t['content']}" for t in st.session_state.todos]
    todo_box.markdown("\n\n".join(lines) or "_아직 계획이 없습니다_")


def run(payload) -> None:
    """stream_mode='updates'로 한 단계씩 받아 todos가 바뀌면 사이드바를, 승인 대기면 카드를 갱신합니다."""
    for update in agent.stream(payload, cfg(), stream_mode="updates"):
        for node, value in update.items():
            if node == "__interrupt__":
                st.session_state.pending = value[0].value["action_requests"][0]
            elif isinstance(value, dict) and value.get("todos"):
                st.session_state.todos = value["todos"]
                render_todos()
    last = agent.get_state(cfg()).values.get("messages", [])[-1]
    if not st.session_state.pending and last.type == "ai" and last.text:
        st.session_state.chat.append(("assistant", last.text))


def submit_prompt(prompt_text: str) -> None:
    st.session_state.thread += 1
    st.session_state.todos = []
    st.session_state.last_decision = None
    st.session_state.chat.append(("user", prompt_text))
    run({"messages": [HumanMessage(prompt_text)]})


if preset_patch and not st.session_state.pending:
    submit_prompt("모임 자동이체 한도를 80,000원으로 올려 주세요")
    st.rerun()

cur_bytes = policy_path.read_bytes()
cur_text = cur_bytes.decode("utf-8")
cur_sha256 = hashlib.sha256(cur_bytes).hexdigest()
hash_match = cur_sha256 == st.session_state.orig_sha256
st.session_state.cur_sha256 = cur_sha256
st.session_state.hash_match = hash_match

st.title("🧭 Deep Agent 하네스 스튜디오")
st.caption(
    "create_deep_agent + TodoListMiddleware(write_todos) + 조건부 interrupt_on(edit_file) — "
    "패치 허용(Approve) · 안전 값 수정 허용(Edit) · 반려(Reject)와 파일 SHA-256 무결성을 실시간 비교합니다"
)
render_todos()

# ── 파일 바이트 / SHA-256 무결성 비교 배지 ──
st.subheader("🔐 정책 파일 바이트 · SHA-256 무결성 비교 배지")
c1, c2, c3, c4 = st.columns(4)
c1.metric("원본 크기 (bytes)", st.session_state.orig_bytes_len)
c2.metric("현재 크기 (bytes)", len(cur_bytes), delta=len(cur_bytes) - st.session_state.orig_bytes_len)
c3.metric("원본 SHA-256", st.session_state.orig_sha256[:12])
c4.metric("현재 SHA-256", cur_sha256[:12])

if hash_match:
    if st.session_state.last_decision == "reject":
        st.success(f"🛡️ 패치 반려(Reject) 검증 완료 — 원본 SHA-256 100% 일치 (`{cur_sha256[:16]}...`, 변경 0 bytes)")
    else:
        st.info(f"🛡️ 원본 무결성 100% 일치 (`{cur_sha256[:16]}...`) — 승인 전까지 파일 바이트는 변경되지 않습니다.")
else:
    st.warning(
        f"✅ 승인된 패치 반영 완료 (`{st.session_state.last_decision}`) — "
        f"SHA-256 변경됨 (`{st.session_state.orig_sha256[:12]}` → `{cur_sha256[:12]}`)"
    )

col_chat, col_file = st.columns([1.2, 1])
with col_file:
    st.subheader("📄 `/club_budget_policy.json` 현재 내용")
    st.code(cur_text, language="json")

with col_chat:
    st.subheader("💬 에이전트 실행 로그 & HITL 승인 데스크")
    for role, text in st.session_state.chat:
        st.chat_message(role).markdown(text)

    if st.session_state.pending:
        req = st.session_state.pending
        with st.container(border=True):
            st.warning(f"⏸️ 고위험 설정 변경 승인 대기: `{req['name']}`")
            st.json(req["args"])
            safe_val = st.text_input(
                "✏️ 안전 값으로 수정 (Edit 버튼 클릭 시 new_string에 반영)",
                value="60000",
                key="safe_new_string",
            )
            b1, b2, b3 = st.columns(3)
            decision = None
            if b1.button("✅ 패치 허용 (Approve)", key="btn_approve", type="primary", width="stretch"):
                decision = {"type": "approve"}
                st.session_state.last_decision = "approve"
            if b2.button("✏️ 안전 값으로 수정 허용 (Edit)", key="btn_edit", width="stretch"):
                decision = {
                    "type": "edit",
                    "edited_action": {
                        "name": req["name"],
                        "args": {**req["args"], "new_string": safe_val},
                    },
                }
                st.session_state.last_decision = "edit"
            if b3.button("❌ 패치 반려 (Reject)", key="btn_reject", width="stretch"):
                decision = {"type": "reject", "message": "총회 의결 전에는 한도를 올릴 수 없습니다."}
                st.session_state.last_decision = "reject"
            if decision:
                st.session_state.pending = None
                run(Command(resume={"decisions": [decision]}))
                st.rerun()

prompt = st.chat_input(
    "예) 모임 자동이체 한도를 80,000원으로 올려 주세요",
    disabled=bool(st.session_state.pending),
)
if prompt:
    submit_prompt(prompt)
    st.rerun()
