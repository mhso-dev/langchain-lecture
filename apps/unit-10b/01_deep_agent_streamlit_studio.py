"""Unit 10B · Deep Agent 하네스 스튜디오 — 할 일 체크리스트(⬜/🔄/✅) + 3버튼 HITL 승인 데스크 + SHA-256 무결성 배지

실행: uv run streamlit run apps/unit-10b/01_deep_agent_streamlit_studio.py
- 기본은 API 비용 $0 데모 모드: RuleChatModel(규칙형 가짜 모델)이 계획 → 읽기 → 수정 → 보고 순서로 도구를 부릅니다.
- 사이드바의 [실제 LLM]을 켜면 gpt-6-luna가 같은 하네스를 구동합니다(.env의 OPENAI_API_KEY 필요).
10B-03 노트북의 create_deep_agent(interrupt_on=...) · TodoListMiddleware를 화면으로 옮긴 것입니다.
"""

from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path

import streamlit as st
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain.agents.middleware import TodoListMiddleware
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from langchain_lecture import load_course_env
from langchain_lecture.fakes import (
    RuleChatModel,
    last_tool_failed,
    make_tool_call_msg,
    no_tool_results,
    tool_result_count_is,
)

load_course_env()
st.set_page_config(page_title="Deep Agent 하네스 스튜디오", page_icon="🧭", layout="wide")

POLICY = '{\n  "club_name": "주말 독서·러닝 동아리",\n  "max_auto_transfer_krw": 50000\n}\n'
ORIG_BYTES = POLICY.encode("utf-8")
ORIG_SHA256 = hashlib.sha256(ORIG_BYTES).hexdigest()
ICON = {"pending": "⬜", "in_progress": "🔄", "completed": "✅"}
STEPS = ["정책 파일 읽기", "자동이체 한도 패치 요청(HITL 승인)", "결과 보고"]


def todos(call_id: str, *statuses: str):
    """데모 대본: 3단계 할 일 목록의 상태만 바꿔 write_todos 호출."""
    return make_tool_call_msg(
        "write_todos",
        {"todos": [{"content": c, "status": s} for c, s in zip(STEPS, statuses)]},
        call_id,
    )


DEMO_RULES = [
    (last_tool_failed, "총무가 패치를 거절하여 정책 파일을 바꾸지 않았습니다. (원본 한도 50,000원 · SHA-256 100% 보존)"),
    (no_tool_results, todos("c1", "in_progress", "pending", "pending")),
    (tool_result_count_is(1), make_tool_call_msg("read_file", {"file_path": "/club_budget_policy.json"}, "c2")),
    (tool_result_count_is(2), todos("c3", "completed", "in_progress", "pending")),
    (
        tool_result_count_is(3),
        make_tool_call_msg(
            "edit_file",
            {"file_path": "/club_budget_policy.json", "old_string": "50000", "new_string": "80000"},
            "c4",
        ),
    ),
    (tool_result_count_is(4), todos("c5", "completed", "completed", "completed")),
]


def build_agent(use_llm: bool):
    """임시 작업 폴더 + 정책 파일 + (데모 또는 실제) 모델로 create_deep_agent 하네스를 만듭니다."""
    ws = Path(tempfile.mkdtemp(prefix="u10b_studio_"))
    (ws / "club_budget_policy.json").write_bytes(ORIG_BYTES)
    if use_llm:
        from langchain_openai import ChatOpenAI

        model = ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0, use_responses_api=False)
    else:
        model = RuleChatModel(
            rules=DEMO_RULES,
            default="승인된 정책 파일 변경을 반영하고 3단계 계획을 모두 마쳤습니다.",
        )
    agent = create_deep_agent(
        model=model,
        middleware=[TodoListMiddleware()],
        checkpointer=InMemorySaver(),
        backend=FilesystemBackend(root_dir=ws, virtual_mode=True),
        interrupt_on={"edit_file": {"allowed_decisions": ["approve", "edit", "reject"]}},
        system_prompt=(
            "write_todos로 3단계 계획을 세우고 진행할 때마다 상태를 갱신하세요. "
            "/club_budget_policy.json을 읽고 edit_file로 한 번만 수정한 뒤 결과를 보고하세요."
        ),
    )
    return agent, ws


with st.sidebar:
    st.header("🧭 할 일 체크리스트 & 제어")
    use_llm = st.toggle("실제 LLM (gpt-6-luna)", value=False, help="끄면 API 비용 $0 데모 모드")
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

if st.session_state.get("mode") != use_llm or "agent" not in st.session_state:
    agent, ws = build_agent(use_llm)
    st.session_state.update(
        mode=use_llm,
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
    if not st.session_state.pending and last.type == "ai" and last.content:
        st.session_state.chat.append(("assistant", last.content))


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
    "패치 허용(Approve) · 안전 값 수정 허용(Edit) · 거절(Reject)과 파일 SHA-256 무결성을 실시간 비교합니다"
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
        st.success(f"🛡️ 패치 거절(Reject) 검증 완료 — 원본 SHA-256 100% 일치 (`{cur_sha256[:16]}...`, 변경 0 bytes)")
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
            if b3.button("❌ 패치 거절 (Reject)", key="btn_reject", width="stretch"):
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
