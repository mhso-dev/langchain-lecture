"""Unit 10B · Deep Agent 하네스 스튜디오 — 할 일 체크리스트(⬜/🔄/✅)가 실시간으로 바뀌고, 파일 수정은 승인 버튼으로.

실행: uv run streamlit run apps/unit-10b/01_deep_agent_streamlit_studio.py
- 기본은 API 비용 $0 데모 모드: RuleChatModel(규칙형 가짜 모델)이 계획 → 읽기 → 수정 → 보고 순서로 도구를 부릅니다.
- 사이드바의 [실제 LLM]을 켜면 gpt-6-luna가 같은 하네스를 구동합니다(.env의 OPENAI_API_KEY 필요).
10B-03 노트북의 create_deep_agent(interrupt_on=...) · TodoListMiddleware를 화면으로 옮긴 것입니다.
"""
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
from langchain_lecture.fakes import RuleChatModel, last_tool_failed, make_tool_call_msg, no_tool_results, tool_result_count_is

load_course_env()
st.set_page_config(page_title="Deep Agent 하네스 스튜디오", page_icon="🧭", layout="wide")
POLICY = '{\n  "club_name": "주말 독서·러닝 동아리",\n  "max_auto_transfer_krw": 50000\n}\n'
ICON = {"pending": "⬜", "in_progress": "🔄", "completed": "✅"}
STEPS = ["정책 파일 읽기", "자동이체 한도를 80,000원으로 수정", "결과 보고"]


def todos(call_id: str, *statuses: str):  # 데모 대본: 3단계 할 일 목록의 상태만 바꿔 write_todos 호출
    return make_tool_call_msg("write_todos", {"todos": [{"content": c, "status": s} for c, s in zip(STEPS, statuses)]}, call_id)


DEMO_RULES = [  # (조건, 응답) — 위에서부터 처음 맞는 규칙. 도구 결과가 몇 개 쌓였는지로 단계를 구분합니다.
    (last_tool_failed, "총무가 거절하여 정책 파일을 바꾸지 않았습니다. (원래 한도 50,000원 유지)"),
    (no_tool_results, todos("c1", "in_progress", "pending", "pending")),
    (tool_result_count_is(1), make_tool_call_msg("read_file", {"file_path": "/club_budget_policy.json"}, "c2")),
    (tool_result_count_is(2), todos("c3", "completed", "in_progress", "pending")),
    (tool_result_count_is(3), make_tool_call_msg(
        "edit_file", {"file_path": "/club_budget_policy.json", "old_string": "50000", "new_string": "80000"}, "c4")),
    (tool_result_count_is(4), todos("c5", "completed", "completed", "completed")),
]


def build_agent(use_llm: bool):
    """임시 작업 폴더 + 정책 파일 + (데모 또는 실제) 모델로 create_deep_agent 하네스를 만듭니다."""
    ws = Path(tempfile.mkdtemp(prefix="u10b_studio_"))
    (ws / "club_budget_policy.json").write_text(POLICY, encoding="utf-8")
    if use_llm:
        from langchain_openai import ChatOpenAI
        model = ChatOpenAI(model="gpt-6-luna", reasoning_effort="none", temperature=0, use_responses_api=False)
    else:
        model = RuleChatModel(rules=DEMO_RULES, default="자동이체 한도를 80,000원으로 바꾸고 3단계 계획을 모두 마쳤습니다.")
    agent = create_deep_agent(
        model=model, middleware=[TodoListMiddleware()], checkpointer=InMemorySaver(),
        backend=FilesystemBackend(root_dir=ws, virtual_mode=True),
        interrupt_on={"edit_file": {"allowed_decisions": ["approve", "reject"]}},  # 파일 수정은 사람 승인 필수
        system_prompt="write_todos로 3단계 계획을 세우고 진행할 때마다 상태를 갱신하세요. "
                      "/club_budget_policy.json을 읽고 edit_file로 한 번만 수정한 뒤 결과를 보고하세요.",
    )
    return agent, ws


with st.sidebar:
    st.header("🧭 할 일 체크리스트")
    use_llm = st.toggle("실제 LLM (gpt-6-luna)", value=False, help="끄면 API 비용 $0 데모 모드")
    todo_box = st.empty()  # 에이전트가 write_todos를 부를 때마다 이 칸만 다시 그립니다
    if st.button("🔄 새 세션"):
        st.session_state.clear()
        st.rerun()

if st.session_state.get("mode") != use_llm:  # 처음 열었거나 모드를 바꾸면 새 하네스
    st.session_state.update(mode=use_llm, chat=[], pending=None, todos=[], thread=0)
    st.session_state.agent, st.session_state.ws = build_agent(use_llm)
agent = st.session_state.agent


def cfg() -> dict:
    return {"configurable": {"thread_id": f"studio-{st.session_state.thread}"}}


def render_todos() -> None:
    lines = [f"{ICON.get(t['status'], '⬜')} {t['content']}" for t in st.session_state.todos]
    todo_box.markdown("\n\n".join(lines) or "_아직 계획이 없습니다_")


def run(payload) -> None:
    """stream_mode="updates"로 한 단계씩 받아 todos가 바뀌면 사이드바를, 승인 대기면 카드를 갱신합니다."""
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


st.title("🧭 Deep Agent 하네스 스튜디오")
st.caption("create_deep_agent + TodoListMiddleware(write_todos) + interrupt_on(edit_file) — 정책 파일은 승인 후에만 바뀝니다")
render_todos()
for role, text in st.session_state.chat:
    st.chat_message(role).markdown(text)
st.code((st.session_state.ws / "club_budget_policy.json").read_text(encoding="utf-8"), language="json")

prompt = st.chat_input("예) 모임 자동이체 한도를 80,000원으로 올려 주세요", disabled=bool(st.session_state.pending))
if prompt:
    st.session_state.thread += 1  # 요청마다 새 스레드 (데모 규칙은 한 스레드 = 한 작업 기준)
    st.session_state.todos = []
    st.session_state.chat.append(("user", prompt))
    run({"messages": [HumanMessage(prompt)]})
    st.rerun()

if st.session_state.pending:
    req = st.session_state.pending
    with st.container(border=True):
        st.warning(f"⏸️ 사람 승인 대기: `{req['name']}`")
        st.json(req["args"])
        col_ok, col_no = st.columns(2)
        decision = None
        if col_ok.button("✅ 승인", type="primary", width="stretch"):
            decision = {"type": "approve"}
        if col_no.button("❌ 거절", width="stretch"):
            decision = {"type": "reject", "message": "총회 의결 전에는 한도를 올릴 수 없습니다."}
        if decision:
            # 재개 전에 pending을 비워 같은 세션에서 버튼이 '차례로' 두 번 처리되는 순차 중복을 막습니다.
            # (한 브라우저 세션 안의 UI 가드입니다. 여러 요청이 동시에 들어오는 서비스에서의 원자적 차단은
            #  Unit 09-04 /resume 엔드포인트처럼 DB 원장·락 계층에서 보장해야 합니다.)
            st.session_state.pending = None
            run(Command(resume={"decisions": [decision]}))
            st.rerun()
