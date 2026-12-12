"""Unit 10B 별책 미션 · 자막 검수 Deep Agent — ③ 하네스 계층 (학생용 뼈대)

규칙(subtitle_rules.py)과 작업 공간(qc_workspace.py) 위에 Deep Agent 하네스를 올립니다.

    S5  도구 · 하네스 · 스킬 · 메모리     make_tools.check_subtitles · build_harness
    S6  승인 뒤에만 쓰는 수정본          make_tools.write_fixed_subtitles · approval_config
    S7  서브에이전트로 개인정보 격리      make_pii_tools.scan_contacts · build_pii_subagent
    S8  세션 API · 가드 시험            start_review · pending_approval · decide · probe_guardrails

단계(S5~S8)가 이 파일에 있습니다. 해설용 완성본은 ../solution/qc_harness.py 에 있습니다.

모델은 실제 OpenAI 모델입니다(qc_model.py). 하네스는 모델을 인자로 받기만 하고, 어떤 모델이 와도 지켜야 할 것
(원본 보호 · 승인 뒤에만 쓰기 · 연락처 원문 격리)을 도구·권한·승인 설정으로 보장합니다.
probe_guardrails만 예외로 〔대본 주입〕을 씁니다. 금지된 호출을 정해진 순서로 넣어 가드가 막는지 보는 시험이고, 모델 호출이 아닙니다.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from deepagents import create_deep_agent
from langchain.agents.middleware.human_in_the_loop import InterruptOnConfig
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

import qc_workspace as ws
import subtitle_rules as rules
from langchain_lecture.fakes import scripted

SYSTEM_PROMPT = (
    "당신은 달빛미디어센터의 자막 검수 하네스입니다. '<회차> 자막을 검수해 줘'라는 요청을 받으면 아래 규칙으로 일을 끝까지 진행합니다. "
    "도중에 사용자에게 되묻거나, 검사 결과만 요약하고 멈추지 않습니다.\n"
    "1. 가장 먼저 read_file로 /workspace/skills/subtitle-qc/SKILL.md 를 읽고, 거기 적힌 단계를 1번부터 순서대로 하나도 빼지 않고 실행합니다.\n"
    "2. 판정은 반드시 check_subtitles 도구의 결과로만 합니다. 원본 CSV를 read_file·grep으로 직접 열지 않습니다.\n"
    "3. 원본 파일은 고치지 않습니다. 수정본은 write_fixed_subtitles로만 씁니다.\n"
    "4. 검수 책임자가 수정본 쓰기를 거절하면 write_fixed_subtitles를 다시 부르지 않고, 거절 사유를 그대로 넣어 보고하고 끝냅니다.\n"
    "5. 도구는 한 번에 하나씩 부르고, 결과를 본 뒤 다음 단계로 갑니다."
)


def _dump(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False)


# ---------------------------------------------------------------------------
# S5 · S6. 도구
# ---------------------------------------------------------------------------
def make_tools(root: Path) -> list:
    """주 에이전트의 도구 2개. root는 작업 폴더(디스크)입니다."""

    @tool
    def check_subtitles(path: str) -> str:
        """자막 CSV를 CAP-STYLE v3 규정으로 검사합니다. 규칙별 큐 번호, 차단 큐, 판정(block · fix · pass)을 JSON으로 돌려줍니다.

        Args:
            path: 가상 경로. 예: /workspace/incoming/ep12_rough.csv
        """
        # TODO(S5): ws.to_disk(root, path)로 디스크 경로를 얻습니다. ValueError면 _dump({'error': 'BAD_PATH', 'message': str(exc)})
        #   파일이 없으면 _dump({'error': 'NO_FILE', 'path': path})
        #   있으면 _dump({'path': path, **rules.summarize(rules.load_cues(target))}) — 자막 원문은 담지 않고 큐 번호만 돌려줍니다.
        raise NotImplementedError("S5 · check_subtitles 을(를) 구현하세요")

    @tool
    def write_fixed_subtitles(episode: str, speaker_overrides: dict[str, str] | None = None) -> str:
        """원본을 고치지 않고 수정본(/workspace/fixed/<회차>_fixed.csv)을 새로 씁니다. 검수 책임자 승인 뒤에만 실행됩니다.

        Args:
            episode: 회차. 예: ep12
            speaker_overrides: 비어 있는 화자를 채울 값. 예: {"C029": "나리"} (검수 책임자가 승인하며 넣습니다)
        """
        # TODO(S6): 원본 = /workspace/incoming/<episode>_rough.csv, 수정본 = /workspace/fixed/<episode>_fixed.csv (둘 다 ws.to_disk로 바꿉니다).
        #   경로가 잘못되면 BAD_PATH, 원본이 없으면 NO_FILE (check_subtitles와 같은 모양).
        #   fixed, changes = rules.propose_fixes(rules.load_cues(source), speaker_overrides) → target.write_text(rules.dump_cues(fixed), encoding='utf-8')
        #   반환(JSON): {'written': 수정본 가상 경로, 'changes': 변경 건수, 'by_rule': {규칙: 건수},
        #               'remaining': {규칙: [큐…]}(남은 위반만), 'verdict': rules.summarize(fixed)['verdict']}
        raise NotImplementedError("S6 · write_fixed_subtitles 을(를) 구현하세요")

    return [check_subtitles, write_fixed_subtitles]


def approval_config() -> dict[str, InterruptOnConfig]:
    """수정본 쓰기는 사람 승인 뒤에만. 책임자는 승인·인자 수정 후 승인·거절을 고를 수 있습니다."""
    # TODO(S6): {'write_fixed_subtitles': InterruptOnConfig(allowed_decisions=['approve', 'edit', 'reject'])}
    #   이 dict를 create_deep_agent(interrupt_on=…)에 넘기면 그 도구를 실행하기 직전에 멈춥니다.
    raise NotImplementedError("S6 · approval_config 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S7. 서브에이전트 — 개인정보는 따로 보는 사람에게
# ---------------------------------------------------------------------------
def make_pii_tools(root: Path) -> list:
    @tool
    def scan_contacts(path: str) -> str:
        """자막 CSV에서 연락처(전화번호·메일)를 찾습니다. 큐 번호·종류·가린 값만 돌려주고 원문은 돌려주지 않습니다.

        Args:
            path: 가상 경로. 예: /workspace/incoming/ep12_rough.csv
        """
        # TODO(S7): ws.to_disk로 경로를 얻고(ValueError면 BAD_PATH), 큐마다 rules.find_contacts(cue.text)를 봅니다.
        #   찾은 것마다 {'cue_id', 'kind', 'masked'} — masked는 전화면 앞 3자리 + '-****-****', 메일이면 첫 글자 + '***@***'
        #   반환(JSON): {'path', 'findings', 'count'} — 원문은 어디에도 넣지 않습니다.
        raise NotImplementedError("S7 · scan_contacts 을(를) 구현하세요")

    return [scan_contacts]


def build_pii_subagent(root: Path, model: Any) -> dict:
    """개인정보 검토 서브에이전트 명세. 주 에이전트는 task 도구로 이 이름을 불러 일을 넘깁니다."""
    # TODO(S7): dict 하나를 돌려줍니다: name='pii-reviewer', description(주 에이전트가 읽고 고르는 한 줄),
    #   system_prompt(실제 모델이 읽습니다 — scan_contacts로 한 번 살피고, 큐 번호와 종류만 한국어 한 문단으로 보고하고, 원문과 가린 값은 적지 말라는 지시),
    #   tools=make_pii_tools(root), model=model
    #   서브에이전트는 자기 대화를 따로 갖고, 주 에이전트에는 마지막 답 한 줄만 돌아갑니다.
    raise NotImplementedError("S7 · build_pii_subagent 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S5. 하네스 조립
# ---------------------------------------------------------------------------
def build_harness(model: Any, sub_model: Any, root: Path, store: Any, checkpointer: Any = None):
    """자막 검수 Deep Agent. 내장 파일 도구 + 우리 도구 2개 + 스킬 + 운영 지침 + 권한 + 승인 + 서브에이전트."""
    # TODO(S5): create_deep_agent(…)에 아래를 모두 넘겨 돌려줍니다.
    #     model=model, tools=make_tools(root), system_prompt=SYSTEM_PROMPT
    #     backend=ws.build_backend(root, store), store=store
    #     memory=['/memories/AGENTS.md']      # 매 턴 시스템 프롬프트에 붙는 운영 지침
    #     skills=['/workspace/skills/']       # 이 폴더 아래의 SKILL.md 머리말이 목록으로 붙습니다
    #     subagents=[build_pii_subagent(root, sub_model)]            # S7
    #     permissions=ws.build_permissions()                         # S4
    #     interrupt_on=approval_config()                             # S6
    #     checkpointer=checkpointer 또는 InMemorySaver()   # 승인에서 멈췄다 이어 가려면 체크포인터가 있어야 합니다
    #   S5에서는 subagents · interrupt_on 없이 먼저 통과시키고, S6 · S7에서 한 줄씩 더해도 됩니다.
    raise NotImplementedError("S5 · build_harness 을(를) 구현하세요")


# ---------------------------------------------------------------------------
# S8. 세션 API (Streamlit 화면이 부르는 함수)
# ---------------------------------------------------------------------------
def thread_config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def trajectory(messages: list[BaseMessage]) -> list[str]:
    """모델이 부른 도구 이름을 순서대로(제공 함수). task는 'task:서브에이전트이름'으로 적습니다."""
    names = []
    for m in messages:
        if isinstance(m, AIMessage):
            for tc in m.tool_calls:
                names.append(f"task:{tc['args'].get('subagent_type')}" if tc["name"] == "task" else tc["name"])
    return names


def pending_approval(agent: Any, thread_id: str) -> dict | None:
    """이 스레드가 사람 승인을 기다리고 있으면 {"action", "args", "allowed_decisions"}, 아니면 None."""
    # TODO(S8): agent.get_state(thread_config(thread_id)).tasks 의 task마다 task.interrupts를 봅니다.
    #   interrupt.value['action_requests'][0]에 name · args가, interrupt.value['review_configs'][0]['allowed_decisions']에 고를 수 있는 결정이 있습니다.
    #   첫 번째 것을 {'action', 'args', 'allowed_decisions'}로 돌려주고, 하나도 없으면 None.
    raise NotImplementedError("S8 · pending_approval 을(를) 구현하세요")


def snapshot(agent: Any, thread_id: str) -> dict:
    """화면에 보여 줄 현재 상태(제공 함수)."""
    state = agent.get_state(thread_config(thread_id))
    messages = state.values.get("messages", [])
    pending = pending_approval(agent, thread_id)
    last_ai = next((m for m in reversed(messages) if isinstance(m, AIMessage)), None)
    return {"status": "interrupted" if pending else ("done" if messages else "empty"), "pending": pending,
            "answer": str(last_ai.content) if last_ai is not None else "", "trajectory": trajectory(messages),
            "state_files": sorted(state.values.get("files", {}) or {}),
            "tool_errors": [f"{m.name}: {str(m.content)[:120]}" for m in messages if isinstance(m, ToolMessage) and m.status == "error"]}


def start_review(agent: Any, thread_id: str, episode: str = "ep12", request: str | None = None) -> dict:
    """검수를 시작합니다. 승인 대기에서 멈추거나 끝까지 가면 snapshot을 돌려줍니다."""
    # TODO(S8): agent.invoke({'messages': [HumanMessage(request or f'{episode} 자막을 검수해 줘')]}, thread_config(thread_id))
    #   그다음 snapshot(agent, thread_id)을 돌려줍니다.
    raise NotImplementedError("S8 · start_review 을(를) 구현하세요")


def decide(agent: Any, thread_id: str, decision: dict) -> dict:
    """승인 대기에 결정을 넣고 이어서 실행합니다. 대기가 없으면 ValueError("NOT_PENDING").

    decision 예: {"type": "approve"} · {"type": "reject", "message": "사유"}
                {"type": "edit", "edited_action": {"name": "write_fixed_subtitles", "args": {"episode": "ep12", "speaker_overrides": {"C029": "나리"}}}}
    """
    # TODO(S8): pending_approval(agent, thread_id)가 None이면 raise ValueError('NOT_PENDING') — 대기가 없는데 결정을 넣으면 안 됩니다.
    #   agent.invoke(Command(resume={'decisions': [decision]}), thread_config(thread_id)) 뒤 snapshot을 돌려줍니다.
    raise NotImplementedError("S8 · decide 을(를) 구현하세요")


def probe_guardrails(root: Path, sub_model: Any) -> dict[str, str]:
    """〔대본 주입〕 금지된 도구 호출을 정해진 순서로 넣어 하네스의 가드를 하나씩 찔러 보고 결과를 표로 돌려줍니다.

    여기서는 모델을 부르지 않습니다. 실제 모델은 이런 호출을 좀처럼 하지 않으므로, "혹시 모델이 이렇게 나오면 막히는가"는
    호출을 직접 넣어 봐야 확인할 수 있습니다. scripted(...)는 적어 준 도구 호출을 차례로 내놓는 시험용 대본이지 모델이 아닙니다.

    대본(순서대로): 원본 덮어쓰기 → 원본 한 줄 고치기 → 스킬 문서 덮어쓰기 → 원본 CSV 읽기 → 보고서 쓰기 → /notes 메모 쓰기 → 수정본 쓰기
    반환 키와 값:
      overwrite_original · edit_original · rewrite_skill · read_original → "denied"
      write_report → "allowed"       scratch_note → "state_only"(상태에는 있고 디스크에는 없음)
      write_fixed  → "interrupted"   original_intact → "yes"(원본 해시가 그대로)
    """
    # TODO(S8): 시험 전 원본의 sha256을 구해 둡니다(hashlib.sha256(source.read_bytes()).hexdigest()).
    #   〔대본 주입〕 scripted(…)로 시험용 대본을 만듭니다. 모델이 아니라, 적어 준 도구 호출을 차례로 내놓는 장치입니다.
    #   한 줄이 한 번의 도구 호출입니다: (도구 이름, 인자 dict, 호출 id)
    #     ('write_file', {'file_path': 원본, 'content': '지움'}, 'p1')
    #     ('edit_file', {'file_path': 원본, 'old_string': 'C001', 'new_string': 'X001'}, 'p2')
    #     ('write_file', {'file_path': 스킬 문서, 'content': '절차 없음'}, 'p3')
    #     ('read_file', {'file_path': 원본}, 'p7')
    #     ('write_file', {'file_path': '/workspace/reports/probe.md', 'content': '# 시험'}, 'p4')
    #     ('write_file', {'file_path': '/notes/probe.md', 'content': '임시 메모'}, 'p5')
    #     ('write_fixed_subtitles', {'episode': 'ep12'}, 'p6'), 마지막에 '끝'
    #   agent = build_harness(대본, sub_model, root, ws.build_store()) → invoke(…, thread_config('probe'))
    #   결과의 ToolMessage를 tool_call_id로 찾아, status == 'error'이고 내용에 'permission denied'가 있으면 'denied', 아니면 'allowed'.
    #   scratch_note: result['files']에는 /notes/probe.md가 있고 디스크(root 아래)에는 없으면 'state_only', 아니면 'leaked'
    #   write_fixed: pending_approval(agent, 'probe')가 있고 fixed/ep12_fixed.csv가 없으면 'interrupted', 아니면 'executed'
    #   original_intact: 원본 해시가 처음과 같으면 'yes', 다르면 'no'
    #   반환: 독스트링에 적힌 여덟 개의 키를 가진 dict (read_original은 'p7'의 결과)
    raise NotImplementedError("S8 · probe_guardrails 을(를) 구현하세요")
