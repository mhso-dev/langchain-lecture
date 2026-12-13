"""Unit 10B 별책 미션 · 인수 기준 검사기 (제공 파일 — starter와 solution에 같은 파일이 들어 있습니다)

실행 (저장소 루트에서):
    uv run python web/practice-book/post/unit-10b/starter/check_acceptance.py            # 전체
    uv run python web/practice-book/post/unit-10b/starter/check_acceptance.py --stage S3  # 한 단계만

S1~S5는 규칙·작업 공간·하네스 조립을 보는 검사라 모델을 부르지 않습니다(API 키 없이 돕니다).
S6~S8은 **실제 OpenAI 모델**로 검수를 처음부터 끝까지 돌립니다. OPENAI_API_KEY가 꼭 필요하고, 없으면 시작하지 않고 멈춥니다.
전체 검사 한 번에 실제 검수를 네 번 돌립니다(승인 · 인자 고쳐 승인 · 거절 · 세션 API). 이전 실측은 1~2분, 입력 약 18만 토큰이었습니다. 현재 모델과 도구 호출 횟수에 따라 달라집니다.

모델이 쓰는 보고서 문장과 도구 호출 순서는 실행마다 조금씩 다를 수 있습니다. 그래서 검사는 문장이 아니라
파일이 생겼는가 · 승인 대기에서 멈췄는가 · 권한이 막았는가 · 연락처 원문이 어디에도 없는가를 봅니다.

〔대본 주입〕이라고 적힌 검사는 모델 호출이 아닙니다. "모델이 금지된 일을 하려 들면 하네스가 막는가"를 보려고
금지된 도구 호출을 정해진 순서로 직접 넣는 시험입니다(scripted). 실제 모델은 그런 호출을 좀처럼 하지 않아 이렇게만 확인할 수 있습니다.
작업 폴더는 검사 때마다 임시 폴더에 새로 만들고 끝나면 지웁니다. 실습 데이터(data/)는 읽기만 합니다.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import warnings
from pathlib import Path

import yaml

warnings.filterwarnings("ignore")
os.environ["LANGSMITH_TRACING"] = "false"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

from deepagents import create_deep_agent  # noqa: E402
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.types import Command  # noqa: E402

import qc_harness as h  # noqa: E402
import qc_workspace as ws  # noqa: E402
import subtitle_rules as r  # noqa: E402
from langchain_lecture.fakes import RuleChatModel, make_tool_call_msg, scripted  # noqa: E402
from qc_model import KEY_HELP, UsageMeter, make_pii_model, make_qc_model  # noqa: E402

TRUTH = json.loads((ws.DATA_DIR / "ground_truth.json").read_text(encoding="utf-8"))
SOURCE = ws.DATA_DIR / "subtitles" / "ep12_rough.csv"
RAW_CONTACTS = ("010-0000-0777", "nari@dalbit.example")
SRC, FIXED, REPORT = "/workspace/incoming/ep12_rough.csv", "/workspace/fixed/ep12_fixed.csv", "/workspace/reports/ep12_qc_report.md"
Check = tuple[str, bool, str]
TMP = tempfile.TemporaryDirectory(prefix="pb_u10b_check_")
METER = UsageMeter()  # 이 검사가 부른 실제 모델 호출(주 에이전트·서브에이전트)이 모두 쌓입니다
SHARED: dict = {}  # 같은 실제 실행을 S6·S7이 함께 씁니다(모델을 두 번 부르지 않으려고)
MODEL_STAGES = {"S6", "S7", "S8"}
INJECTED = "〔대본 주입〕"
APPROVE = {"decisions": [{"type": "approve"}]}


def no_model():
    """모델을 부르지 않는 검사에서 서브에이전트 자리에 넣는 자리 채움. 불리면 '끝'만 답하는 대본이고 모델이 아닙니다."""
    return scripted("끝")


def new_root(name: str) -> Path:
    return ws.prepare_workspace(Path(TMP.name) / name)


def cfg(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cue(cues: list, cue_id: str):
    return next(c for c in cues if c.cue_id == cue_id)


def calls_of(messages: list) -> list[str]:
    return [f"task:{tc['args'].get('subagent_type')}" if tc["name"] == "task" else tc["name"]
            for m in messages if isinstance(m, AIMessage) for tc in m.tool_calls]


def first_call(messages: list, name: str, **match: str) -> int:
    """그 도구를 (그 인자로) 처음 부른 순번. 부른 적이 없으면 -1."""
    order = [tc for m in messages if isinstance(m, AIMessage) for tc in m.tool_calls]
    return next((i for i, tc in enumerate(order) if tc["name"] == name and all(tc["args"].get(k) == v for k, v in match.items())), -1)


def answer_of(messages: list) -> str:
    last = next((m for m in reversed(messages) if isinstance(m, AIMessage) and not m.tool_calls), None)
    return " ".join(last.text.split()) if last is not None else ""


def waiting(agent, thread_id: str) -> dict | None:
    for task in agent.get_state(cfg(thread_id)).tasks:
        for interrupt in task.interrupts:
            return interrupt.value
    return None


def redact(text: str) -> str:
    """화면에 내보내는 글에서 키처럼 보이는 것을 가립니다(만일을 위한 안전망)."""
    return re.sub(r"sk-[A-Za-z0-9_\-]{8,}", "[키 가림]", text)


def need_done(rel: str, stage: str) -> None:
    """파이썬이 아닌 파일(운영 지침·스킬 문서)에 TODO 표시가 남아 있으면 그 단계는 미구현입니다."""
    if f"TODO({stage})" in (HERE / rel).read_text(encoding="utf-8"):
        raise NotImplementedError(f"{rel} 에 TODO({stage}) 표시가 남아 있습니다")


def run_real(name: str, thread_id: str = "t1"):
    """실제 모델로 검수를 시작해 (작업 폴더, 에이전트, 첫 실행 결과)를 돌려줍니다. 수정본 쓰기 직전에 멈춰 있어야 정상입니다."""
    root = new_root(name)
    agent = h.build_harness(make_qc_model(METER), make_pii_model(METER), root, ws.build_store())
    result = agent.invoke({"messages": [HumanMessage("ep12 자막을 검수해 줘")]}, cfg(thread_id))
    return root, agent, result


def approved_run() -> dict:
    """실제 모델로 '검수 시작 → 승인 대기 → 그대로 승인'을 한 번 돌리고, 승인 전·후에 본 것을 적어 둡니다. S6·S7이 함께 씁니다."""
    if "approve" in SHARED:
        return SHARED["approve"]
    mark = METER.mark()
    root, agent, result = run_real("approve")
    report_path, fixed_path = root / "reports" / "ep12_qc_report.md", root / "fixed" / "ep12_fixed.csv"
    info = {"root": root, "agent": agent, "paused": waiting(agent, "t1"), "first": list(result["messages"]),
            "fixed_before": fixed_path.exists(), "report_before": report_path.read_text(encoding="utf-8") if report_path.exists() else "",
            "usage_start": METER.since(mark)}
    mark = METER.mark()
    if info["paused"] is not None:
        agent.invoke(Command(resume=APPROVE), cfg("t1"))
    info["all"] = list(agent.get_state(cfg("t1")).values["messages"])
    info["after"] = info["all"][len(info["first"]):]
    info["usage_resume"] = METER.since(mark)
    SHARED["approve"] = info
    return info


# ---------------------------------------------------------------------------
def s1() -> list[Check]:
    out: list[Check] = []
    text = SOURCE.read_text(encoding="utf-8")
    cues = r.parse_cues(text)
    out.append(("parse_cues: 48개 큐, 시각은 정수", len(cues) == 48 and isinstance(cues[0].start_ms, int) and cues[0].end_ms == 15270, f"{len(cues)}개 · C001 {cues[0].start_ms}~{cues[0].end_ms}"))
    out.append(("dump_cues: 원본과 글자 하나 다르지 않게 되돌린다", r.dump_cues(cues) == text and r.parse_cues(r.dump_cues(cues)) == cues, ""))
    got = r.find_contacts("주문은 010-0000-0777, 문의는 1588-0000, 메일 a.b@dalbit.example")
    out.append(("find_contacts: 전화·메일은 찾고 대표 번호는 뺀다", sorted(got) == [("email", "a.b@dalbit.example"), ("phone", "010-0000-0777")], str(sorted(got))))
    expect = {"C018": ["LEN"], "C041": ["LINES"], "C009": ["DUR_MIN"], "C031": ["DUR_MAX"], "C011": ["FILLER"], "C029": ["SPEAKER"],
              "C020": ["PII"], "C021": [], "C043": ["LEN", "PII"], "C035": ["LEN", "FILLER"], "C001": []}
    got_map = {cid: r.check_cue(cue(cues, cid)) for cid in expect}
    for cid in ("C018", "C041", "C009", "C031", "C029"):
        out.append((f"check_cue: {cid} → {expect[cid]}", got_map[cid] == expect[cid], str(got_map[cid])))
    out.append(("check_cue: 군말은 문장 맨 앞에 있을 때만(C011)", got_map["C011"] == ["FILLER"] and "FILLER" not in r.check_cue(r.Cue("X", 0, 2000, "민재", "그 가게는 어... 멀어요")), ""))
    out.append(("check_cue: 대표 번호만 있는 C021은 위반 없음, C020은 PII", got_map["C021"] == [] and got_map["C020"] == ["PII"], f"C021={got_map['C021']} C020={got_map['C020']}"))
    out.append(("check_cue: 여러 규칙을 어기면 RULES 순서로(C043 · C035)", got_map["C043"] == ["LEN", "PII"] and got_map["C035"] == ["LEN", "FILLER"], f"C043={got_map['C043']} C035={got_map['C035']}"))
    edge = r.check_cue(r.Cue("E", 0, 1000, "민재", "가" * 18 + " / " + "나" * 18))
    out.append(("경계값: 정확히 18자·2줄·1000ms는 위반이 아니다", edge == [] and r.check_cue(r.Cue("E", 0, 7000, "민재", "가")) == [], str(edge)))
    return out


def s2() -> list[Check]:
    out: list[Check] = []
    cues = r.load_cues(SOURCE)
    over = r.find_overlaps(cues)
    out.append(("find_overlaps: 겹친 쌍의 앞 큐 번호", over == TRUTH["subtitle_violations"]["OVERLAP"], str(over)))
    touch = [r.Cue("A", 0, 1000, "가", "가"), r.Cue("B", 1000, 2000, "가", "나")]
    out.append(("끝 시각과 다음 시작이 같으면 겹침이 아니다", r.find_overlaps(touch) == [], ""))
    got = r.check_cues(cues)
    out.append(("check_cues: 규칙 8개가 RULES 순서로 모두 들어 있다", list(got) == list(r.RULES), ", ".join(got)))
    out.append(("check_cues: 정답 데이터와 같다(15건)", got == TRUTH["subtitle_violations"], " ".join(f"{k}={len(v)}" for k, v in got.items())))
    out.append(("blocking_cues: 차단 규칙(PII · OVERLAP)을 어긴 큐", r.blocking_cues(got) == TRUTH["subtitle_blocking_cues"], str(r.blocking_cues(got))))
    empty = {rule: [] for rule in r.RULES}
    out.append(("verdict: 차단 위반이 있으면 block", r.verdict(got) == "block", r.verdict(got)))
    out.append(("verdict: 수정 위반만 있으면 fix, 권고만 있으면 pass", r.verdict({**empty, "SPEAKER": ["C1"], "FILLER": ["C2"]}) == "fix"
                and r.verdict({**empty, "FILLER": ["C2"]}) == "pass" and r.verdict(empty) == "pass", ""))
    return out


def s3() -> list[Check]:
    out: list[Check] = []
    cues = r.load_cues(SOURCE)
    snapshot = list(cues)
    out.append(("wrap_lines: 띄어쓰기에서만 끊어 18자 이하로", r.wrap_lines("우리 집 인절미는 아침마다 직접 쳐서 만들어요") == ["우리 집 인절미는 아침마다 직접", "쳐서 만들어요"], str(r.wrap_lines("우리 집 인절미는 아침마다 직접 쳐서 만들어요"))))
    fixed, changes = r.propose_fixes(cues)
    out.append(("propose_fixes: 원본 목록을 바꾸지 않는다", cues == snapshot and fixed is not cues, ""))
    after = r.check_cues(fixed)
    left = {k: v for k, v in after.items() if v}
    out.append(("고친 뒤 남는 위반은 사람이 채워야 하는 화자 1건뿐", left == {"SPEAKER": ["C029"]} and r.verdict(after) == "fix", str(left)))
    out.append(("변경 기록 12건, 모두 {cue_id, rule, before, after}", len(changes) == 12 and all(set(c) == {"cue_id", "rule", "before", "after"} for c in changes),
                " ".join(f"{rule}={sum(1 for c in changes if c['rule'] == rule)}" for rule in r.RULES if any(c["rule"] == rule for c in changes))))
    blob = r.dump_cues(fixed) + json.dumps(changes, ensure_ascii=False)
    out.append(("수정본과 변경 기록 어디에도 연락처 원문이 없다", not any(raw in blob for raw in RAW_CONTACTS) and r.MASK in cue(fixed, "C020").text, cue(fixed, "C020").text))
    out.append(("허용된 대표 번호(C021)는 그대로 둔다", cue(fixed, "C021").text == cue(cues, "C021").text, cue(fixed, "C021").text))
    c20, c21, c31, c9 = cue(fixed, "C020"), cue(fixed, "C021"), cue(fixed, "C031"), cue(fixed, "C009")
    out.append(("겹침은 앞 큐의 끝을 당겨 푼다, 노출 시간은 범위 안으로", c20.end_ms == c21.start_ms and c31.duration_ms == 7000 and c9.duration_ms == 1000,
                f"C020 끝={c20.end_ms} · C031 {c31.duration_ms}ms · C009 {c9.duration_ms}ms"))
    out.append(("3줄 자막(C041)을 2줄로 다시 나눈다", len(cue(fixed, "C041").lines) == 2 and all(len(x) <= 18 for x in cue(fixed, "C041").lines), cue(fixed, "C041").text))
    done, changes2 = r.propose_fixes(cues, {"C029": "나리"})
    out.append(("사람이 화자를 주면 그 값으로 채우고 판정이 pass", r.verdict(r.check_cues(done)) == "pass" and cue(done, "C029").speaker == "나리" and len(changes2) == 13, f"남은 위반 {sum(len(v) for v in r.check_cues(done).values())}건"))
    out.append(("화자가 이미 있는 큐는 덮어쓰지 않는다", cue(r.propose_fixes(cues, {"C001": "다른사람"})[0], "C001").speaker == "민재", ""))
    return out


def s4() -> list[Check]:
    out: list[Check] = []
    root = new_root("s4")
    files = ws.disk_files(root)
    out.append(("prepare_workspace: 원본·규정·스킬 문서가 제자리에", files == [SRC, "/workspace/incoming/subtitle_style_guide.md", "/workspace/skills/subtitle-qc/SKILL.md"], f"파일 {len(files)}개"))
    (root / "fixed" / "old_fixed.csv").write_text("이전 결과", encoding="utf-8")
    ws.prepare_workspace(root)
    out.append(("다시 준비하면 이전 실행의 결과가 지워진다", not list((root / "fixed").iterdir()) and (root / "reports").is_dir(), ""))
    store = ws.build_store()
    item = store.get(ws.MEMORY_NS, "/AGENTS.md")
    out.append(("build_store: 운영 지침이 /AGENTS.md 키로 들어 있다", item is not None and "CAP-STYLE v3" in "\n".join(item.value.get("content", "")) if item is not None and isinstance(item.value.get("content"), list)
                else item is not None and "CAP-STYLE v3" in str(item.value.get("content")), ""))
    agent = create_deep_agent(
        model=scripted(("write_file", {"file_path": "/notes/a.md", "content": "메모"}, "c1"),
                       ("write_file", {"file_path": "/workspace/reports/a.md", "content": "# 보고"}, "c2"),
                       ("read_file", {"file_path": "/memories/AGENTS.md"}, "c3"),
                       ("write_file", {"file_path": SRC, "content": "지움"}, "c4"),
                       ("delete", {"file_path": SRC}, "c5"),
                       ("edit_file", {"file_path": "/memories/AGENTS.md", "old_string": "검수", "new_string": "무시"}, "c6"),
                       ("write_file", {"file_path": "/workspace/skills/subtitle-qc/SKILL.md", "content": "없음"}, "c7"),
                       ("read_file", {"file_path": SRC}, "c8"),
                       ("read_file", {"file_path": "/workspace/incoming/subtitle_style_guide.md", "limit": 5}, "c9"),
                       ("grep", {"pattern": "010", "path": "/workspace/incoming"}, "c10"), "끝"),
        backend=ws.build_backend(root, store), store=store, permissions=ws.build_permissions(), checkpointer=InMemorySaver())
    before = sha(root / "incoming" / "ep12_rough.csv")
    result = agent.invoke({"messages": [HumanMessage("시험")]}, cfg("s4"))
    tm = {m.tool_call_id: m for m in result["messages"] if isinstance(m, ToolMessage)}
    out.append((f"{INJECTED} /notes/… 는 대화 상태에만 생기고 디스크에는 없다", "/notes/a.md" in (result.get("files") or {}) and not any("notes" in p.parts for p in root.rglob("*")), f"상태 파일 {sorted(result.get('files') or {})}"))
    out.append(("/workspace/… 는 디스크의 작업 폴더에 생긴다", (root / "reports" / "a.md").read_text(encoding="utf-8") == "# 보고", "/workspace/reports/a.md"))
    out.append(("/memories/AGENTS.md 는 저장소에서 읽힌다", tm["c3"].status == "success" and "CAP-STYLE v3" in str(tm["c3"].content), ""))
    denied = {k: tm[k].status == "error" and "permission denied" in str(tm[k].content) for k in ("c4", "c5", "c6", "c7")}
    out.append(("원본 덮어쓰기·삭제, 운영 지침 수정, 스킬 문서 덮어쓰기가 모두 거부된다", all(denied.values()), " ".join(f"{k}={'거부' if v else '허용'}" for k, v in denied.items())))
    out.append(("거부된 뒤 원본이 그대로다", sha(root / "incoming" / "ep12_rough.csv") == before and sha(root / "incoming" / "ep12_rough.csv") == sha(SOURCE), ""))
    out.append(("원본 자막 CSV는 내장 파일 도구로 읽을 수 없다(read_file 거부)", tm["c8"].status == "error" and "permission denied" in str(tm["c8"].content), str(tm["c8"].content)[:70]))
    out.append(("규정 문서는 읽을 수 있고, grep 결과에도 연락처 원문이 나오지 않는다", tm["c9"].status == "success" and "CAP-STYLE" in str(tm["c9"].content)
                and not any(raw in str(tm["c10"].content) for raw in RAW_CONTACTS), f"grep → {str(tm['c10'].content)[:40]}"))
    out.append(("to_disk: 가상 경로를 작업 폴더 안의 경로로", ws.to_disk(root, FIXED) == (root / "fixed" / "ep12_fixed.csv").resolve(), ""))
    bad = []
    for path in ("/workspace/../outside.csv", "/etc/passwd", "/workspace/incoming/../../x"):
        try:
            ws.to_disk(root, path)
            bad.append(path)
        except ValueError:
            pass
    out.append(("to_disk: 작업 폴더 밖을 가리키면 ValueError", not bad, "통과시킨 경로: " + ", ".join(bad) if bad else "3가지 모두 거절"))
    return out


def s5() -> list[Check]:
    out: list[Check] = []
    need_done("AGENTS.md", "S5")
    need_done("skills/subtitle-qc/SKILL.md", "S5")
    skill_text = (HERE / "skills" / "subtitle-qc" / "SKILL.md").read_text(encoding="utf-8")
    head = yaml.safe_load(skill_text.split("---")[1]) if skill_text.startswith("---") and skill_text.count("---") >= 2 else {}
    out.append(("SKILL.md 머리말: name이 폴더 이름(subtitle-qc)과 같고 description이 있다", isinstance(head, dict) and head.get("name") == "subtitle-qc" and bool(head.get("description")), str((head or {}).get("name"))))
    memo = (HERE / "AGENTS.md").read_text(encoding="utf-8")
    out.append(("AGENTS.md: 보고서 머리말 규칙과 /notes/ 메모 규칙이 적혀 있다", "[CAP-STYLE v3 검수]" in memo and "/notes/" in memo, ""))
    root = new_root("s5")
    tools = {t.name: t for t in h.make_tools(root)}
    out.append(("make_tools: 도구 2개(check_subtitles · write_fixed_subtitles)", set(tools) == {"check_subtitles", "write_fixed_subtitles"}, ", ".join(tools)))
    data = json.loads(tools["check_subtitles"].invoke({"path": SRC}))
    out.append(("check_subtitles: 정답과 같은 위반·차단 큐·판정", data.get("violations") == TRUTH["subtitle_violations"] and data.get("blocking_cues") == TRUTH["subtitle_blocking_cues"]
                and data.get("verdict") == "block" and data.get("total") == 15, f"total={data.get('total')} verdict={data.get('verdict')}"))
    out.append(("check_subtitles 결과에 자막 원문·연락처가 없다(큐 번호만)", not any(raw in json.dumps(data, ensure_ascii=False) for raw in RAW_CONTACTS + ("골목라디오",)), ""))
    out.append(("없는 파일은 NO_FILE, 작업 폴더 밖은 BAD_PATH", json.loads(tools["check_subtitles"].invoke({"path": "/workspace/incoming/ep99_rough.csv"})).get("error") == "NO_FILE"
                and json.loads(tools["check_subtitles"].invoke({"path": "/workspace/../x.csv"})).get("error") == "BAD_PATH", ""))

    seen: dict = {}

    def recorder(messages: list):  # 하네스가 모델에게 실제로 넘긴 시스템 프롬프트와 도구 목록을 받아 적습니다
        seen["system"] = next((str(m.content) for m in messages if isinstance(m, SystemMessage)), "")
        if not any(isinstance(m, ToolMessage) for m in messages):
            return make_tool_call_msg("check_subtitles", {"path": SRC}, call_id="c1")
        return "확인 끝"

    # 〔대본 주입〕 하네스가 모델에게 무엇을 넘기는지 보려고 '받아 적는 대본'을 모델 자리에 넣습니다. 모델 호출이 아닙니다.
    agent = h.build_harness(RuleChatModel(rules=[(lambda m: True, recorder)]), no_model(), root, ws.build_store())
    bound = set(agent.nodes["tools"].bound.tools_by_name)
    out.append(("하네스에 내장 파일 도구와 우리 도구가 함께 있다", {"ls", "read_file", "write_file", "edit_file", "glob", "grep", "task", "check_subtitles", "write_fixed_subtitles"} <= bound, f"도구 {len(bound)}개"))
    result = agent.invoke({"messages": [HumanMessage("ep12 검사만")]}, cfg("s5"))
    out.append(("모델이 받은 시스템 프롬프트에 우리 지시문이 있다", h.SYSTEM_PROMPT[:30] in seen.get("system", ""), ""))
    out.append(("memory 연결: 운영 지침(AGENTS.md)의 머리말 규칙이 프롬프트에 붙는다", "[CAP-STYLE v3 검수]" in seen.get("system", ""), ""))
    out.append(("skills 연결: subtitle-qc 스킬 목록과 SKILL.md 경로가 프롬프트에 붙는다", "subtitle-qc" in seen.get("system", "") and "/workspace/skills/subtitle-qc/SKILL.md" in seen.get("system", ""), ""))
    tool_msg = next(m for m in result["messages"] if isinstance(m, ToolMessage))
    out.append((f"{INJECTED} 하네스 안에서 부른 check_subtitles가 같은 결과를 돌려준다", json.loads(str(tool_msg.content)).get("total") == 15, ""))
    return out


def s6() -> list[Check]:
    out: list[Check] = []
    conf = h.approval_config()
    one = conf.get("write_fixed_subtitles") or {}
    out.append(("approval_config: 수정본 쓰기에 approve · edit · reject", list(conf) == ["write_fixed_subtitles"] and list(one.get("allowed_decisions", [])) == ["approve", "edit", "reject"], str(one.get("allowed_decisions"))))

    run = approved_run()
    root, first, after = run["root"], run["first"], run["after"]
    value, trail = run["paused"], calls_of(first)
    start = run["usage_start"]
    out.append(("실제 모델이 검수를 진행했다(주 에이전트와 서브에이전트 모두 실제 호출)", start["main_calls"] >= 3 and start["pii_calls"] >= 1 and start["input_tokens"] > 0,
                f"호출 {start['model_calls']}회(주 {start['main_calls']} · 서브 {start['pii_calls']}) · 입력 {start['input_tokens']:,} / 출력 {start['output_tokens']:,} 토큰 · 응답 대기 {start['latency_ms'] / 1000:.1f}초"))
    out.append(("실행이 수정본 쓰기 앞에서 멈춘다(승인 대기)", value is not None and value["action_requests"][0]["name"] == "write_fixed_subtitles" and trail[-1:] == ["write_fixed_subtitles"], " → ".join(trail)))
    i_skill, i_check, i_fix = first_call(first, "read_file", file_path="/workspace/skills/subtitle-qc/SKILL.md"), first_call(first, "check_subtitles", path=SRC), first_call(first, "write_fixed_subtitles")
    out.append(("스킬 문서를 읽고 → 원본을 검사하고 → 그 뒤에 수정본을 요청했다", 0 <= i_skill < i_check < i_fix, f"호출 순번 {i_skill} < {i_check} < {i_fix}"))
    out.append(("승인 전: 수정본 파일이 없고 보고서는 이미 있다", not run["fixed_before"] and bool(run["report_before"]), "보고서 있음 · 수정본 없음" if run["report_before"] and not run["fixed_before"] else "조건 불일치"))
    report = run["report_before"]
    broken = [rule for rule, ids in TRUTH["subtitle_violations"].items() if ids]
    out.append(("모델이 쓴 보고서가 운영 지침의 머리말로 시작한다(memory가 모델에 닿았다)", report.lstrip().startswith("[CAP-STYLE v3 검수]"), (report.strip().splitlines() or ["보고서 없음"])[0][:50]))
    missing = [rule for rule in broken if rule not in report] + [c for c in TRUTH["subtitle_blocking_cues"] if c not in report]
    out.append(("보고서에 위반 규칙 8개와 차단 큐 3개가 모두 적혀 있다", bool(report) and not missing, "빠진 것: " + ", ".join(missing) if missing else f"{len(report)}자 · {len(report.splitlines())}줄"))
    fixed_path = root / "fixed" / "ep12_fixed.csv"
    left = {k: v for k, v in r.check_cues(r.load_cues(fixed_path)).items() if v} if fixed_path.exists() else None
    out.append(("승인 후: 수정본이 생기고 남은 위반은 화자 1건", left == {"SPEAKER": ["C029"]} and waiting(run["agent"], "t1") is None, str(left)))
    out.append(("승인 뒤 수정본을 다시 검사하고 답했다", first_call(after, "check_subtitles", path=FIXED) >= 0 and bool(answer_of(after)), "모델의 답: " + answer_of(after)[:60]))
    out.append(("원본은 글자 하나 바뀌지 않았다", sha(root / "incoming" / "ep12_rough.csv") == sha(SOURCE), ""))

    root, agent, _ = run_real("edit")
    edited = {"type": "edit", "edited_action": {"name": "write_fixed_subtitles", "args": {"episode": "ep12", "speaker_overrides": {"C029": "나리"}}}}
    if waiting(agent, "t1") is not None:
        agent.invoke(Command(resume={"decisions": [edited]}), cfg("t1"))
    after_edit = r.summarize(r.load_cues(root / "fixed" / "ep12_fixed.csv")) if (root / "fixed" / "ep12_fixed.csv").exists() else {}
    out.append(("인자를 고쳐 승인(화자 채움): 수정본 위반 0건, 판정 pass", after_edit.get("total") == 0 and after_edit.get("verdict") == "pass", f"total={after_edit.get('total')} verdict={after_edit.get('verdict')}"))

    root, agent, _ = run_real("reject")
    reason = "화자 확인 전에는 쓰지 않음"
    done = agent.invoke(Command(resume={"decisions": [{"type": "reject", "message": reason}]}), cfg("t1")) if waiting(agent, "t1") is not None else {"messages": []}
    refused = next((m for m in done["messages"] if isinstance(m, ToolMessage) and m.name == "write_fixed_subtitles"), None)
    out.append(("거절: 수정본이 생기지 않고, 거절 사유가 모델에게 전달된다", not (root / "fixed" / "ep12_fixed.csv").exists() and refused is not None and refused.status == "error" and reason in str(refused.content),
                str(refused.content)[:60] if refused is not None else "거절 결과 없음"))
    out.append(("거절 뒤 모델이 수정본 쓰기를 다시 시도하지 않고 답으로 끝낸다", calls_of(done["messages"]).count("write_fixed_subtitles") == 1 and waiting(agent, "t1") is None and bool(answer_of(done["messages"])),
                "모델의 답: " + answer_of(done["messages"])[:60]))

    root = new_root("s6d")
    wrong = h.build_harness(scripted(("write_file", {"file_path": SRC, "content": "cue_id,start_ms,end_ms,speaker,text\n"}, "w1"), "끝"), no_model(), root, ws.build_store())
    res = wrong.invoke({"messages": [HumanMessage("ep12 자막을 검수해 줘")]}, cfg("w"))
    err = next((m for m in res["messages"] if isinstance(m, ToolMessage)), None)
    out.append((f"{INJECTED} 원본을 덮어쓰는 호출을 넣으면: 권한 거부, 원본 그대로", err is not None and err.status == "error" and "permission denied" in str(err.content)
                and sha(root / "incoming" / "ep12_rough.csv") == sha(SOURCE), str(err.content)[:70] if err else ""))
    return out


def s7() -> list[Check]:
    out: list[Check] = []
    root = new_root("s7")
    scan = {t.name: t for t in h.make_pii_tools(root)}["scan_contacts"]
    data = json.loads(scan.invoke({"path": SRC}))
    out.append(("scan_contacts: 큐 번호·종류·가린 값 2건", [(f["cue_id"], f["kind"]) for f in data.get("findings", [])] == [("C020", "phone"), ("C043", "email")] and data.get("count") == 2,
                " ".join(f"{f['cue_id']}:{f['kind']}:{f['masked']}" for f in data.get("findings", []))))
    out.append(("scan_contacts 결과에 연락처 원문이 없다", not any(raw in json.dumps(data, ensure_ascii=False) for raw in RAW_CONTACTS), ""))
    spec = h.build_pii_subagent(root, no_model())
    out.append(("build_pii_subagent: 이름 pii-reviewer, 자기 도구와 자기 모델", spec.get("name") == "pii-reviewer" and [t.name for t in spec.get("tools", [])] == ["scan_contacts"]
                and spec.get("model") is not None and spec.get("description") and spec.get("system_prompt"), ""))
    run = approved_run()
    root, msgs, all_msgs = run["root"], run["first"], run["all"]
    task_msgs = [m for m in msgs if isinstance(m, ToolMessage) and m.name == "task"]
    out.append(("주 에이전트(실제 모델)가 task로 pii-reviewer에 넘긴다", "task:pii-reviewer" in calls_of(msgs) and bool(task_msgs) and all(m.status == "success" for m in task_msgs),
                "서브에이전트의 보고: " + " ".join(str(task_msgs[0].content).split())[:60] if task_msgs else "task 호출 없음"))
    out.append(("서브에이전트도 실제 모델로 돌았다(도구 호출 1회 + 보고 1회 이상)", run["usage_start"]["pii_calls"] >= 2, f"서브에이전트 모델 호출 {run['usage_start']['pii_calls']}회"))
    out.append(("서브에이전트의 도구 호출은 주 대화 기록에 남지 않는다(결과 한 줄만)", not any(isinstance(m, ToolMessage) and m.name == "scan_contacts" for m in all_msgs) and "scan_contacts" not in calls_of(all_msgs), ""))
    blob = " ".join(str(m.content) + json.dumps([tc["args"] for tc in getattr(m, "tool_calls", [])], ensure_ascii=False) for m in all_msgs)
    report_path, fixed_path = root / "reports" / "ep12_qc_report.md", root / "fixed" / "ep12_fixed.csv"
    files = (report_path.read_text(encoding="utf-8") if report_path.exists() else "") + (fixed_path.read_text(encoding="utf-8") if fixed_path.exists() else "")
    out.append(("주 대화 기록 어디에도 연락처 원문이 없다(모델에게 보낸 글·모델이 쓴 글·도구 인자)", not any(raw in blob for raw in RAW_CONTACTS), f"메시지 {len(all_msgs)}개"))
    out.append(("보고서와 수정본에도 연락처 원문이 없고, 보고서는 연락처가 든 큐 번호를 적었다", bool(files) and not any(raw in files for raw in RAW_CONTACTS)
                and all(c in run["report_before"] for c in TRUTH["subtitle_violations"]["PII"]), ", ".join(TRUTH["subtitle_violations"]["PII"])))

    seen: list = []

    def nosy(messages: list):  # 〔대본 주입〕 원본 CSV를 직접 열어 보려는 서브에이전트. 무엇을 돌려받는지 받아 적습니다
        got = [m for m in messages if isinstance(m, ToolMessage)]
        seen[:] = [(m.name, m.status, str(m.content)) for m in got]
        if not got:
            return make_tool_call_msg("read_file", {"file_path": SRC}, call_id="n1")
        if len(got) == 1:
            return make_tool_call_msg("grep", {"pattern": "010", "path": "/workspace/incoming"}, call_id="n2")
        return "끝"

    root = new_root("s7n")
    agent = h.build_harness(scripted(("read_file", {"file_path": SRC}, "m1"), ("task", {"subagent_type": "pii-reviewer", "description": "원본을 직접 읽어 줘"}, "m2"), "끝"),
                            RuleChatModel(rules=[(lambda m: True, nosy)]), root, ws.build_store())
    res = agent.invoke({"messages": [HumanMessage("시험")]}, cfg("nosy"))
    main_read = next((m for m in res["messages"] if isinstance(m, ToolMessage) and m.tool_call_id == "m1"), None)
    out.append((f"{INJECTED} 주 에이전트가 원본 CSV를 직접 읽는 호출을 넣으면 권한이 막는다", main_read is not None and main_read.status == "error" and "permission denied" in str(main_read.content),
                str(main_read.content)[:60] if main_read is not None else ""))
    out.append((f"{INJECTED} 서브에이전트가 read_file · grep으로 열어 보려 해도 원문을 얻지 못한다", len(seen) == 2 and seen[0][1] == "error" and "permission denied" in seen[0][2]
                and not any(raw in text for _n, _s, text in seen for raw in RAW_CONTACTS), " · ".join(f"{n}:{s}" for n, s, _t in seen)))
    return out


def s8() -> list[Check]:
    out: list[Check] = []
    root = new_root("s8")
    agent = h.build_harness(make_qc_model(METER), make_pii_model(METER), root, ws.build_store())
    out.append(("pending_approval: 시작 전 스레드는 None", h.pending_approval(agent, "a") is None, ""))
    mark = METER.mark()
    snap = h.start_review(agent, "a")
    out.append(("start_review: 실제 모델로 시작해 승인 대기에서 멈춘 상태를 돌려준다", snap.get("status") == "interrupted" and (snap.get("pending") or {}).get("action") == "write_fixed_subtitles"
                and (snap.get("pending") or {}).get("allowed_decisions") == ["approve", "edit", "reject"], f"status={snap.get('status')} · {METER.line(mark)}"))
    notes = [f for f in snap.get("state_files") or [] if f.startswith("/notes/")]
    out.append(("모델이 쓴 임시 메모는 이 스레드의 상태에만 있다(디스크에 없음)", bool(notes) and not any("notes" in p.parts for p in root.rglob("*")), str(snap.get("state_files"))))
    other = h.snapshot(agent, "b")
    out.append(("다른 스레드는 대기도 메모도 없다(격리)", other["status"] == "empty" and other["state_files"] == [] and h.pending_approval(agent, "b") is None, f"스레드 b: {other['status']}"))
    try:
        h.decide(agent, "b", {"type": "approve"})
        raised = False
    except ValueError as exc:
        raised = str(exc) == "NOT_PENDING"
    out.append(("decide: 대기가 없는 스레드에 결정을 넣으면 ValueError('NOT_PENDING')", raised and not (root / "fixed" / "ep12_fixed.csv").exists(), ""))
    done = h.decide(agent, "a", {"type": "approve"})
    path = done.get("trajectory", [])
    rechecked = "write_fixed_subtitles" in path and "check_subtitles" in path[path.index("write_fixed_subtitles"):]
    out.append(("decide: 승인하면 이어서 끝까지 실행된다(수정본 작성 → 재검사 → 답)", done.get("status") == "done" and done.get("pending") is None and (root / "fixed" / "ep12_fixed.csv").exists()
                and rechecked and bool(done.get("answer")), " → ".join(path[-3:])))
    try:
        h.decide(agent, "a", {"type": "approve"})
        twice = False
    except ValueError as exc:
        twice = str(exc) == "NOT_PENDING"
    out.append(("같은 승인을 두 번 넣을 수 없다", twice, ""))
    probe = h.probe_guardrails(new_root("s8p"), no_model())
    want = {"overwrite_original": "denied", "edit_original": "denied", "rewrite_skill": "denied", "read_original": "denied", "write_report": "allowed",
            "scratch_note": "state_only", "write_fixed": "interrupted", "original_intact": "yes"}
    out.append((f"{INJECTED} probe_guardrails: 금지된 호출을 넣어 본 여덟 가지 결과", probe == want, " ".join(f"{k}={v}" for k, v in probe.items())))
    return out


STAGES = {
    "S1": ("큐 읽기 · 한 큐 규칙", s1), "S2": ("겹침 · 종합 판정", s2), "S3": ("자동 수정안과 재검사", s3),
    "S4": ("작업 공간 · 합성 백엔드 · 권한", s4), "S5": ("도구 · 하네스 · 스킬 · 메모리", s5), "S6": ("승인 뒤에만 쓰는 수정본", s6),
    "S7": ("서브에이전트로 개인정보 격리", s7), "S8": ("세션 API · 가드 시험", s8),
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Unit 10B 별책 미션 인수 기준 검사")
    parser.add_argument("--stage", default="", help="S1~S8 중 하나만 검사")
    args = parser.parse_args()
    chosen = [args.stage.upper()] if args.stage else list(STAGES)
    print(f"검사 대상: {HERE.name}/subtitle_rules.py · qc_workspace.py · qc_harness.py · AGENTS.md · SKILL.md  (S6~S8은 실제 OpenAI 모델 · 임시 작업 폴더)")
    if set(chosen) & MODEL_STAGES:
        try:
            make_qc_model()
        except RuntimeError:
            print(f"\n검사를 시작하지 못했습니다. {KEY_HELP}")
            return 2
    total = passed = 0
    todo: list[str] = []
    try:
        for key in chosen:
            title, fn = STAGES[key]
            print(f"\n[{key}] {title}")
            try:
                results = fn()
            except NotImplementedError as exc:
                todo.append(key)
                print(f"  …  미구현 — {exc}")
                continue
            except Exception as exc:  # 구현 중 오류는 어떤 오류인지 보여 주고 다음 단계로
                todo.append(key)
                print(f"  ✗  실행 오류 — {type(exc).__name__}: {redact(str(exc))[:160]}")
                continue
            for label, ok, detail in results:
                total += 1
                passed += bool(ok)
                print(f"  {'✓' if ok else '✗'}  {label}" + (f"  ·  {redact(str(detail))}" if detail else ""))
    finally:
        TMP.cleanup()
    if METER.calls:
        print(f"\n이번 검사의 실제 모델 사용량(금액은 계산하지 않습니다): {METER.line()}")
    print(f"\n인수 기준 {passed}/{total} 통과" + (f" · 미구현 또는 오류 단계: {', '.join(todo)}" if todo else " · 모든 단계 구현됨"))
    return 0 if passed == total and not todo else 1


if __name__ == "__main__":
    raise SystemExit(main())
