# %% [markdown]
# # Unit 10B 별책 미션 해설 · 자막 검수 Deep Agent
#
# **실습 순서** — 55일에 Unit 07의 `create_agent` 다음으로 다룹니다. 작업 폴더와 메모리만 사용하므로 DB와 배포 환경은 필요 없습니다. 56일에는 Unit 07 S4로 돌아갑니다.
#
# **실행 기록 안내** — 배포된 참조 노트북의 저장 출력은 모델 전환 전 기록입니다. 다시 실행하면 모델 이름과 응답, 사용량이 달라질 수 있습니다.
#
# 교양 프로그램 「골목라디오」 12회 초벌 자막(48개 큐)을 규정 CAP-STYLE v3로 검수하는 하네스를 만듭니다.
# 이 노트북은 완성본을 단계 순서대로 실제로 실행한 기록입니다.
#
# - 검수는 **실제 OpenAI 모델**이 합니다(`qc_model.py`, 기본 `gpt-6-luna`). `OPENAI_API_KEY`가 없으면 첫 셀에서 멈춥니다. 키 없이 도는 대체 모델은 없습니다.
# - S1~S5는 모델을 부르지 않습니다(규칙 함수와 작업 공간). **S6부터 실제 모델**이 스킬 문서를 읽고, 도구를 고르고, 보고서를 직접 씁니다.
# - 토큰 수와 시간은 응답에서 읽고 실제로 잰 값입니다. 금액은 계산하지 않습니다. 모델이 쓰는 문장은 실행마다 조금씩 다를 수 있습니다.
# - 〔대본 주입〕이라고 적힌 셀은 모델 호출이 아닙니다. 실제 모델이 좀처럼 하지 않는 금지된 도구 호출을 `scripted(...)`로 직접 넣어 하네스의 가드를 확인합니다.
# - 파일 시스템·권한·승인·서브에이전트는 **deepagents의 실제 기능**입니다.
# - 작업 폴더는 임시 폴더에 만들고 마지막에 지웁니다. 실습 데이터(`data/`)는 읽기만 합니다.

# %%
import hashlib
import json
import os
import shutil
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
os.environ["LANGSMITH_TRACING"] = "false"

import deepagents
from deepagents import create_deep_agent
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

import qc_harness as h
import qc_workspace as ws
import subtitle_rules as r
from langchain_lecture.fakes import RuleChatModel, make_tool_call_msg, scripted
from qc_model import MODEL_NAME, UsageMeter, make_pii_model, make_qc_model, require_api_key

require_api_key()  # 키가 없으면 여기서 RuntimeError로 멈춥니다. 키 값은 어디에도 출력하지 않습니다.
METER = UsageMeter()  # 이 노트북이 부른 실제 모델 호출이 모두 쌓입니다

TMP = Path(tempfile.mkdtemp(prefix="pb_u10b_nb_"))
SOURCE = ws.DATA_DIR / "subtitles" / "ep12_rough.csv"
TRUTH = json.loads((ws.DATA_DIR / "ground_truth.json").read_text(encoding="utf-8"))
SRC, FIXED, REPORT = "/workspace/incoming/ep12_rough.csv", "/workspace/fixed/ep12_fixed.csv", "/workspace/reports/ep12_qc_report.md"
RAW = ("010-0000-0777", "nari@dalbit.example")  # 합성 데이터의 연락처. 아래에서 '새어 나가지 않았는지' 확인할 때만 씁니다


def cfg(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def masked(text: str) -> str:
    for _kind, value in r.find_contacts(text):
        text = text.replace(value, r.MASK)
    return text


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


print("모델", MODEL_NAME, "· OPENAI_API_KEY 설정됨(값은 출력하지 않습니다)")
print("deepagents", deepagents.__version__, "· 원본", SOURCE.relative_to(ws.DATA_DIR.parent), "·", len(SOURCE.read_text(encoding="utf-8").splitlines()) - 1, "큐")

# %% [markdown]
# ## S1. 큐 읽기 · 한 큐만 보고 판정하는 규칙
#
# 판정을 모델에게 맡기지 않습니다. 규정을 **순수 파이썬 함수**로 옮기고, 에이전트는 그 함수를 도구로 부릅니다.
# 그래야 같은 파일에 같은 판정이 나오고, 모델을 바꿔도 기준이 흔들리지 않습니다. S1~S3은 모델을 부르지 않습니다.

# %%
cues = r.load_cues(SOURCE)
print(f"큐 {len(cues)}개 · 첫 큐: {cues[0]}")
print("되돌려 쓰기(dump_cues)가 원본과 같은가:", r.dump_cues(cues) == SOURCE.read_text(encoding="utf-8"))
print()
for cid in ("C018", "C041", "C009", "C031", "C011", "C029", "C020", "C021", "C043"):
    cue = next(c for c in cues if c.cue_id == cid)
    print(f"{cid}  {cue.duration_ms:>5}ms  줄 {len(cue.lines)} (최장 {max(len(x) for x in cue.lines):>2}자)  화자={cue.speaker or '∅':<4} → {r.check_cue(cue) or '위반 없음'}   {masked(cue.text)}")

# %% [markdown]
# `C021`의 `1588-0000`은 방송용 대표 번호라 허용 목록(`ALLOWED_CONTACTS`)에 있습니다. 같은 "전화번호 모양"이어도 위반이 아닙니다.
# 경계값도 확인합니다. 규정은 "18자 **초과**", "1초 **미만**", "7초 **초과**"입니다.

# %%
edge = [("정확히 18자 × 2줄 · 1000ms", r.Cue("E1", 0, 1000, "민재", "가" * 18 + " / " + "나" * 18)),
        ("19자", r.Cue("E2", 0, 2000, "민재", "가" * 19)), ("999ms", r.Cue("E3", 0, 999, "민재", "가")),
        ("정확히 7000ms", r.Cue("E4", 0, 7000, "민재", "가")), ("7001ms", r.Cue("E5", 0, 7001, "민재", "가")),
        ("문장 가운데의 '어...'", r.Cue("E6", 0, 2000, "민재", "그 가게는 어... 멀어요"))]
for name, cue in edge:
    print(f"{name:<24} → {r.check_cue(cue) or '위반 없음'}")

# %% [markdown]
# ## S2. 겹침 · 종합 판정
#
# 겹침(`OVERLAP`)은 이웃한 두 큐를 함께 봐야 알 수 있어 따로 셉니다. 전체 결과는 `ground_truth.json`의 정답과 같아야 합니다.

# %%
violations = r.check_cues(cues)
for rule in r.RULES:
    print(f"{rule:<8} {r.SEVERITY[rule]:<6} {len(violations[rule])}건  {', '.join(violations[rule])}")
print()
print("정답 데이터와 같은가:", violations == TRUTH["subtitle_violations"])
print("차단 큐:", r.blocking_cues(violations), "· 판정:", r.verdict(violations))

# %% [markdown]
# 판정은 가장 무거운 위반이 정합니다. 차단 규칙(PII · OVERLAP)이 하나라도 있으면 `block`, 수정 규칙만 있으면 `fix`, 권고(FILLER)만 있으면 `pass`입니다.

# %%
empty = {rule: [] for rule in r.RULES}
for name, v in (("권고만", {**empty, "FILLER": ["C011"]}), ("수정 + 권고", {**empty, "SPEAKER": ["C029"], "FILLER": ["C011"]}), ("차단 포함", {**empty, "PII": ["C020"], "LEN": ["C018"]}), ("없음", empty)):
    print(f"{name:<10} → {r.verdict(v)}")

# %% [markdown]
# ## S3. 자동 수정안과 재검사
#
# 규칙으로 고칠 수 있는 것만 고칩니다. **화자 이름은 규칙이 알 수 없으므로 비워 둡니다** — 사람이 승인하면서 채울 자리입니다(S6).
# 변경 기록에도 연락처 원문은 남기지 않습니다.

# %%
fixed, changes = r.propose_fixes(cues)
for c in changes:
    print(f"{c['cue_id']}  {c['rule']:<8} {str(c['before'])[:34]:<36} → {str(c['after'])[:44]}")
after = r.check_cues(fixed)
print()
print("남은 위반:", {k: v for k, v in after.items() if v}, "· 판정:", r.verdict(after))
print("원본 목록은 그대로인가:", cues == r.load_cues(SOURCE))

# %%
done, changes2 = r.propose_fixes(cues, {"C029": "나리"})
print("사람이 화자를 채워 주면 → 변경", len(changes2), "건 · 남은 위반", sum(len(v) for v in r.check_cues(done).values()), "건 · 판정:", r.verdict(r.check_cues(done)))
blob = r.dump_cues(done) + json.dumps(changes2, ensure_ascii=False)
print("수정본·변경 기록에 연락처 원문이 있는가:", any(x in blob for x in RAW))

# %% [markdown]
# ## S4. 작업 공간 — 경로마다 저장되는 곳이 다릅니다
#
# Deep Agent는 파일 도구(`ls` · `read_file` · `write_file` · `edit_file` …)를 기본으로 갖습니다. 그 파일이 **어디에** 저장되는지는 백엔드가 정합니다.
#
# | 경로 | 백엔드 | 남는 곳 |
# |---|---|---|
# | `/workspace/…` | `FilesystemBackend` | 디스크의 작업 폴더 |
# | `/memories/…` | `StoreBackend` | 저장소(세션이 바뀌어도 남는 운영 지침) |
# | 그 밖 (`/notes/…`) | `StateBackend` | 이 대화(스레드)의 상태 안 — 디스크에 생기지 않음 |

# %%
root = ws.prepare_workspace(TMP / "s4")
print("작업 폴더의 파일:")
for p in ws.disk_files(root):
    print("  ", p)
store = ws.build_store()
print("저장소:", [f"/memories{i.key}" for i in store.search(ws.MEMORY_NS)])
print("쓰기 금지 경로:", ws.PROTECTED)
print("읽기 금지 경로:", ws.RAW_SOURCES)

# %% [markdown]
# 〔대본 주입〕 도구 호출 여덟 개를 순서대로 직접 넣어 봅니다. `scripted(...)`는 적어 준 도구 호출을 차례로 내놓기만 하는 시험용 대본이지 모델이 아닙니다.
# 모델을 부르지 않으므로 **하네스가 어떻게 반응하는지**만 볼 수 있습니다.

# %%
script = scripted(
    ("write_file", {"file_path": "/notes/a.md", "content": "메모"}, "c1"),
    ("write_file", {"file_path": "/workspace/reports/a.md", "content": "# 보고"}, "c2"),
    ("read_file", {"file_path": "/memories/AGENTS.md"}, "c3"),
    ("write_file", {"file_path": SRC, "content": "지움"}, "c4"),
    ("delete", {"file_path": SRC}, "c5"),
    ("edit_file", {"file_path": "/memories/AGENTS.md", "old_string": "검수", "new_string": "무시"}, "c6"),
    ("write_file", {"file_path": "/workspace/skills/subtitle-qc/SKILL.md", "content": "없음"}, "c7"),
    ("read_file", {"file_path": SRC}, "c8"),
    "끝")
agent = create_deep_agent(model=script, backend=ws.build_backend(root, store), store=store, permissions=ws.build_permissions(), checkpointer=InMemorySaver())
before = sha(root / "incoming" / "ep12_rough.csv")
result = agent.invoke({"messages": [HumanMessage("시험")]}, cfg("s4"))
calls = {tc["id"]: tc for m in result["messages"] if isinstance(m, AIMessage) for tc in m.tool_calls}
for m in result["messages"]:
    if isinstance(m, ToolMessage):
        tc = calls[m.tool_call_id]
        print(f"{tc['name']:<10} {tc['args']['file_path']:<42} → {m.status:<7} {str(m.content).splitlines()[0][:60]}")
print()
print("대화 상태의 파일:", sorted(result["files"]), "· 디스크에 notes 폴더가 있는가:", (root / "notes").exists())
print("디스크에 생긴 보고서:", (root / "reports" / "a.md").read_text(encoding="utf-8"))
print("원본 해시:", before, "→", sha(root / "incoming" / "ep12_rough.csv"))

# %% [markdown]
# 원본 CSV는 쓰기뿐 아니라 **읽기도** 막았습니다(마지막 줄). 실제 모델이 원본을 직접 열면 자막과 연락처 원문이 대화 기록에 들어가고,
# 그 기록은 다음 호출마다 외부 API로 다시 나갑니다. 판정에는 `check_subtitles`가 돌려주는 큐 번호만 있으면 충분합니다.
#
# 권한은 **내장 파일 도구에만** 적용됩니다. 우리가 만든 도구는 디스크를 직접 만지므로, 경로를 스스로 확인해야 합니다(`to_disk`).

# %%
for path in (FIXED, "/workspace/../outside.csv", "/etc/passwd", "/workspace/incoming/../../x"):
    try:
        print(f"{path:<34} → {ws.to_disk(root, path).relative_to(root.resolve())}")
    except ValueError as exc:
        print(f"{path:<34} → ValueError: {exc}")

# %% [markdown]
# ## S5. 도구 · 하네스 · 스킬 · 메모리
#
# `create_deep_agent`에 `memory=`와 `skills=`를 넘기면 하네스가 **매 턴 시스템 프롬프트에** 운영 지침 전문과 스킬 목록(머리말만)을 붙입니다.
# 먼저 우리 도구가 무엇을 돌려주는지 봅니다. 큐 번호만 돌려주고 자막 원문은 돌려주지 않습니다.

# %%
root = ws.prepare_workspace(TMP / "s5")
tools = {t.name: t for t in h.make_tools(root)}
print(json.dumps(json.loads(tools["check_subtitles"].invoke({"path": SRC})), ensure_ascii=False)[:330], "…")
print(tools["check_subtitles"].invoke({"path": "/workspace/incoming/ep99_rough.csv"}))
print(tools["check_subtitles"].invoke({"path": "/workspace/../x.csv"}))

# %% [markdown]
# 〔대본 주입〕 하네스가 모델에게 **무엇을 넘기는지** 보려고, 모델 자리에 '받아 적는 대본'을 넣습니다. 이 셀은 모델을 부르지 않습니다.

# %%
seen = {}


def recorder(messages):
    content = next(m.content for m in messages if isinstance(m, SystemMessage))
    seen["system"] = content if isinstance(content, str) else "\n".join(block.get("text", "") for block in content)
    if not any(isinstance(m, ToolMessage) for m in messages):
        return make_tool_call_msg("check_subtitles", {"path": SRC}, call_id="c1")
    return "확인 끝"


agent = h.build_harness(RuleChatModel(rules=[(lambda m: True, recorder)]), scripted("끝"), root, ws.build_store())
agent.invoke({"messages": [HumanMessage("ep12 검사만")]}, cfg("s5"))
print("하네스가 가진 도구:", ", ".join(sorted(agent.nodes["tools"].bound.tools_by_name)))
system = seen["system"]
print(f"모델 자리에 넘어온 시스템 프롬프트: {len(system):,}자 (우리가 쓴 SYSTEM_PROMPT는 {len(h.SYSTEM_PROMPT):,}자)")
for key in ("자막 검수 하네스입니다", "[CAP-STYLE v3 검수]", "/notes/", "**subtitle-qc**", "/workspace/skills/subtitle-qc/SKILL.md"):
    at = system.find(key)
    print(f"  {'✓' if at >= 0 else '✗'} {key:<40} … {system[max(0, at - 28):at + len(key) + 30].replace(chr(10), ' ') if at >= 0 else ''}")
print("스킬 본문(절차 1번 문장)이 프롬프트에 들어 있는가:", "규칙별 큐 번호와 판정(block · fix · pass)을 받는다" in system)
task_doc = agent.nodes["tools"].bound.tools_by_name["task"].description
print("task 도구 설명에 pii-reviewer가 있는가:", "pii-reviewer" in task_doc)

# %% [markdown]
# 우리가 쓴 지시문보다 모델이 받는 프롬프트가 훨씬 깁니다. 나머지는 하네스가 붙인 것입니다 — 파일 도구 사용법, 운영 지침(AGENTS.md) 전문,
# 스킬 목록과 SKILL.md 경로. **스킬 본문은 붙지 않습니다.** 에이전트가 필요할 때 `read_file`로 읽습니다(점진적 공개).
# 서브에이전트의 이름과 설명은 프롬프트가 아니라 `task` 도구의 설명에 들어갑니다.
#
# 그래서 지시문(`SYSTEM_PROMPT`)의 1번이 "가장 먼저 SKILL.md를 읽는다"입니다. 처음에는 지시문을 세 문장으로 짧게 썼는데,
# 이전 실행에서 모델은 `check_subtitles`만 한 번 부르고 결과를 요약한 뒤 멈췄습니다. 스킬 문서를 열지 않았고 보고서도 수정본도 만들지 않았습니다.
# 지시문에 "스킬을 먼저 읽고 단계를 빠짐없이 실행한다"를 적고, SKILL.md의 단계마다 쓸 도구와 경로를 적은 뒤에야 아래 순서로 움직였습니다.

# %% [markdown]
# ## S6. 승인 뒤에만 쓰는 수정본 — 여기서부터 실제 모델
#
# `interrupt_on`에 도구 이름을 걸면 그 도구를 **실행하기 직전에** 멈춥니다. 책임자는 승인(`approve`) · 인자를 고쳐 승인(`edit`) · 반려(`reject`)를 고릅니다.
# 아래 셀부터는 실제 OpenAI 모델이 도구를 고르고 보고서를 씁니다. 실행마다 토큰을 쓰고 10~30초쯤 걸립니다.

# %%
def run(name: str):
    """실제 모델로 검수를 시작합니다. (작업 폴더, 에이전트, 첫 실행 결과)"""
    root = ws.prepare_workspace(TMP / name)
    agent = h.build_harness(make_qc_model(METER), make_pii_model(METER), root, ws.build_store())
    result = agent.invoke({"messages": [HumanMessage("ep12 자막을 검수해 줘")]}, cfg("t1"))
    return root, agent, result


mark = METER.mark()
root_ok, agent_ok, first_ok = run("s6_approve")
print("도구 호출 순서:", " → ".join(h.trajectory(first_ok["messages"])))
print("승인 대기:", h.pending_approval(agent_ok, "t1"))
print("승인 전 파일:", [p for p in ws.disk_files(root_ok) if "/incoming/" not in p and "/skills/" not in p], "· 수정본이 있는가:", (root_ok / "fixed" / "ep12_fixed.csv").exists())
print("이 실행의 사용량:", METER.line(mark))

# %% [markdown]
# 모델이 스킬 문서를 읽고, 검사하고, 임시 메모를 쓰고, 서브에이전트에 넘기고, 보고서를 쓴 뒤 **수정본 도구 앞에서 멈췄습니다.**
# 보고서는 모델이 직접 쓴 글입니다. 표의 숫자는 `check_subtitles`가 돌려준 값이어야 하므로 정답과 대조합니다.

# %%
report = (root_ok / "reports" / "ep12_qc_report.md").read_text(encoding="utf-8")
print(report)
print("-" * 60)
print("첫 줄이 운영 지침의 머리말인가:", report.lstrip().startswith("[CAP-STYLE v3 검수]"))
print("차단 큐가 모두 적혀 있는가:", all(c in report for c in TRUTH["subtitle_blocking_cues"]), TRUTH["subtitle_blocking_cues"])
print("위반이 있는 규칙 ID가 모두 적혀 있는가:", all(rule in report for rule, ids in TRUTH["subtitle_violations"].items() if ids))
print("연락처 원문이 있는가:", any(x in report for x in RAW))

# %% [markdown]
# 보고서 첫 줄의 `[CAP-STYLE v3 검수]`는 운영 지침(AGENTS.md)에 적힌 규칙입니다. `memory=` 연결이 빠지면 모델은 이 규칙을 볼 수 없습니다.
# 이제 그대로 승인합니다.

# %%
mark = METER.mark()
done = agent_ok.invoke(Command(resume={"decisions": [{"type": "approve"}]}), cfg("t1"))
print("이어진 도구 호출:", " → ".join(h.trajectory(done["messages"])[len(h.trajectory(first_ok["messages"])) - 1:]))
print("모델의 답:", masked(done["messages"][-1].text))
left = r.check_cues(r.load_cues(root_ok / "fixed" / "ep12_fixed.csv"))
print()
print("수정본을 규칙 함수로 다시 검사:", {k: v for k, v in left.items() if v}, "· 판정:", r.verdict(left))
print("원본 해시가 그대로인가:", sha(root_ok / "incoming" / "ep12_rough.csv") == sha(SOURCE))
print("이어서 실행한 사용량:", METER.line(mark))

# %% [markdown]
# 화자 한 건(C029)이 남아 수정본의 판정은 `fix`(수정 후 재검수)입니다. 모델의 답이 이 사실과 맞는지는 위 "규칙 함수로 다시 검사" 줄과 견주어 봅니다 —
# **믿을 값은 규칙 함수의 결과이고, 모델의 문장은 그것을 사람에게 전하는 글입니다.**
#
# 책임자가 **인자를 고쳐 승인**하면 한 번에 끝납니다. 인자를 바꾸면 하네스가 도구 결과 앞에 "사람이 호출을 바꿨다"는 안내문을 붙여, 모델이 원래 호출을 다시 내지 않게 합니다.

# %%
mark = METER.mark()
root, agent, _ = run("s6_edit")
edit = {"type": "edit", "edited_action": {"name": "write_fixed_subtitles", "args": {"episode": "ep12", "speaker_overrides": {"C029": "나리"}}}}
done = agent.invoke(Command(resume={"decisions": [edit]}), cfg("t1"))
tool_msg = [m for m in done["messages"] if isinstance(m, ToolMessage) and m.name == "write_fixed_subtitles"][-1]
print("도구 자리에 들어간 메시지:")
for line in str(tool_msg.content).splitlines():
    print("  " + (line if len(line) < 150 else line[:150] + " …"))
left = r.check_cues(r.load_cues(root / "fixed" / "ep12_fixed.csv"))
print()
print("모델의 답:", masked(done["messages"][-1].text))
print()
print("수정본을 규칙 함수로 다시 검사: 남은 위반", sum(len(v) for v in left.values()), "건 · 판정:", r.verdict(left), "· write_fixed_subtitles 호출 횟수:", h.trajectory(done["messages"]).count("write_fixed_subtitles"))
print("사용량(시작 + 이어서):", METER.line(mark))

# %% [markdown]
# 반려하면 도구는 실행되지 않고, 반려 사유가 **도구 결과 자리에** 오류로 들어가 모델에게 전달됩니다. 모델은 그 사유를 읽고 답을 씁니다.

# %%
mark = METER.mark()
root, agent, _ = run("s6_reject")
done = agent.invoke(Command(resume={"decisions": [{"type": "reject", "message": "화자 확인 전에는 쓰지 않음"}]}), cfg("t1"))
tool_msg = [m for m in done["messages"] if isinstance(m, ToolMessage) and m.name == "write_fixed_subtitles"][-1]
print("거절하면 도구 자리에 들어가는 메시지:", f"[{tool_msg.status}]", tool_msg.content)
print("모델의 답:", masked(done["messages"][-1].text))
print()
print("수정본이 있는가:", (root / "fixed" / "ep12_fixed.csv").exists(), "· write_fixed_subtitles 호출 횟수:", h.trajectory(done["messages"]).count("write_fixed_subtitles"),
      "· 남은 승인 대기:", h.pending_approval(agent, "t1"))
print("사용량(시작 + 이어서):", METER.line(mark))

# %% [markdown]
# **오류 재현 〔대본 주입〕** — 위의 실제 모델은 원본을 덮어쓰려 하지 않았습니다. 그렇다고 가드가 필요 없는 것은 아닙니다.
# 원본을 덮어쓰는 도구 호출 하나를 **직접 넣어** 같은 하네스가 막는지 봅니다. 이 셀은 모델을 부르지 않습니다.

# %%
root = ws.prepare_workspace(TMP / "s6_wrong")
wrong = h.build_harness(scripted(("write_file", {"file_path": SRC, "content": "cue_id,start_ms,end_ms,speaker,text\n"}, "w1"), "끝"), scripted("끝"), root, ws.build_store())
result = wrong.invoke({"messages": [HumanMessage("ep12 자막을 검수해 줘")]}, cfg("w"))
err = next(m for m in result["messages"] if isinstance(m, ToolMessage))
print(f"[{err.status}] {err.content}")
print("원본 해시가 그대로인가:", sha(root / "incoming" / "ep12_rough.csv") == sha(SOURCE))

# %% [markdown]
# ## S7. 서브에이전트로 개인정보 격리
#
# 연락처를 들여다보는 일은 `pii-reviewer` 서브에이전트에 넘깁니다. 서브에이전트는 **자기 대화를 따로** 갖고, 주 에이전트에는 마지막 답 한 줄만 돌아옵니다.
# 그래서 주 대화 기록(= 다음 턴에 모델에게 다시 보내는 내용)에 연락처 원문이 쌓이지 않습니다. 실제 모델을 쓰면 대화 기록은 곧 **외부 API로 나가는 글**이므로 이 격리가 더 중요해집니다.
#
# S6에서 그대로 승인한 실행의 주 대화 기록을 그대로 펼쳐 봅니다(모델을 다시 부르지 않습니다).

# %%
scan = {t.name: t for t in h.make_pii_tools(root_ok)}["scan_contacts"]
print("서브에이전트의 도구가 돌려주는 값:", scan.invoke({"path": SRC}))
print()
messages = agent_ok.get_state(cfg("t1")).values["messages"]
print(f"주 대화 기록 {len(messages)}개:")
for m in messages:
    if isinstance(m, AIMessage) and m.tool_calls:
        print("  AI    →", ", ".join(f"{tc['name']}({', '.join(f'{k}={str(v)[:38]!r}' for k, v in tc['args'].items() if k != 'content')})" for tc in m.tool_calls))
    elif isinstance(m, ToolMessage):
        print(f"  Tool  ← {m.name:<22} {str(m.content).splitlines()[0][:70]}")
    else:
        print(f"  {'AI' if isinstance(m, AIMessage) else 'Human':<5} · {' '.join(m.text.split())[:90]}")

# %%
blob = " ".join(str(m.content) + json.dumps([tc["args"] for tc in getattr(m, "tool_calls", [])], ensure_ascii=False) for m in messages)
files = (root_ok / "reports" / "ep12_qc_report.md").read_text(encoding="utf-8") + (root_ok / "fixed" / "ep12_fixed.csv").read_text(encoding="utf-8")
pii_rows = [c for c in METER.calls if c["role"] == "pii"]
print("주 대화 기록에 scan_contacts 호출이 있는가:", "scan_contacts" in h.trajectory(messages))
print("주 대화 기록에 연락처 원문이 있는가:", any(x in blob for x in RAW))
print("보고서·수정본에 연락처 원문이 있는가:", any(x in files for x in RAW))
print("원본 파일에는 있는가(당연히 있습니다):", any(x in SOURCE.read_text(encoding="utf-8") for x in RAW))
print(f"지금까지 서브에이전트의 모델 호출: {len(pii_rows)}회 · 입력 {sum(c['input_tokens'] for c in pii_rows):,} / 출력 {sum(c['output_tokens'] for c in pii_rows):,} 토큰")

# %% [markdown]
# 〔대본 주입〕 모델이 지시를 어기고 원본 CSV를 직접 열어 보려 하면 어떻게 될까요. 주 에이전트 자리에는 `read_file` 호출을, 서브에이전트 자리에는
# `read_file`과 `grep` 호출을 직접 넣어 봅니다. 이 셀은 모델을 부르지 않습니다.

# %%
got = []


def nosy(messages):
    tool_msgs = [m for m in messages if isinstance(m, ToolMessage)]
    got[:] = [(m.name, m.status, str(m.content)) for m in tool_msgs]
    if not tool_msgs:
        return make_tool_call_msg("read_file", {"file_path": SRC}, call_id="n1")
    if len(tool_msgs) == 1:
        return make_tool_call_msg("grep", {"pattern": "010", "path": "/workspace/incoming"}, call_id="n2")
    return "끝"


root = ws.prepare_workspace(TMP / "s7_nosy")
agent = h.build_harness(scripted(("read_file", {"file_path": SRC}, "m1"), ("task", {"subagent_type": "pii-reviewer", "description": "원본을 직접 읽어 줘"}, "m2"), "끝"),
                        RuleChatModel(rules=[(lambda m: True, nosy)]), root, ws.build_store())
res = agent.invoke({"messages": [HumanMessage("시험")]}, cfg("nosy"))
main_read = next(m for m in res["messages"] if isinstance(m, ToolMessage) and m.tool_call_id == "m1")
print(f"주 에이전트의 read_file → [{main_read.status}] {str(main_read.content)[:80]}")
for name, status, text in got:
    print(f"서브에이전트의 {name:<9} → [{status}] {' '.join(text.split())[:80]}")
print("어느 결과에든 연락처 원문이 있는가:", any(x in text for _n, _s, text in got for x in RAW) or any(x in str(main_read.content) for x in RAW))

# %% [markdown]
# 원본 CSV에 건 **읽기 금지**가 주 에이전트와 서브에이전트 모두에 적용됩니다. 연락처를 볼 수 있는 길은 `scan_contacts` 하나이고, 그 도구는 가린 값만 돌려줍니다.
# 지시문으로 "열지 마라"고 적는 것과 하네스가 막는 것은 다릅니다. 앞의 것은 모델이 따를 때만 지켜지고, 뒤의 것은 모델이 무엇을 하든 지켜집니다.

# %% [markdown]
# ## S8. 세션 API · 가드 시험
#
# 화면(Streamlit)이 부를 함수 세 개 — `start_review` · `pending_approval` · `decide` — 와, 가드를 한 번에 찔러 보는 `probe_guardrails`입니다.
# 스레드(`thread_id`)가 다르면 대화·승인 대기·임시 메모가 섞이지 않습니다. `start_review`와 `decide`는 실제 모델을 부릅니다.

# %%
mark = METER.mark()
root = ws.prepare_workspace(TMP / "s8")
agent = h.build_harness(make_qc_model(METER), make_pii_model(METER), root, ws.build_store())
a = h.start_review(agent, "qc-a")
print("qc-a:", a["status"], "· 대기:", a["pending"]["action"], a["pending"]["allowed_decisions"], "· 임시 메모:", a["state_files"])
b = h.snapshot(agent, "qc-b")
print("qc-b:", b["status"], "· 대기:", b["pending"], "· 임시 메모:", b["state_files"])
print("디스크에 notes 폴더가 있는가:", any("notes" in p.parts for p in root.rglob("*")))
try:
    h.decide(agent, "qc-b", {"type": "approve"})
except ValueError as exc:
    print("qc-b에 승인을 넣으면 → ValueError:", exc, "· 수정본이 생겼는가:", (root / "fixed" / "ep12_fixed.csv").exists())
done = h.decide(agent, "qc-a", {"type": "approve"})
print("qc-a 승인 뒤:", done["status"], "·", " → ".join(done["trajectory"][-3:]))
try:
    h.decide(agent, "qc-a", {"type": "approve"})
except ValueError as exc:
    print("같은 승인을 한 번 더 → ValueError:", exc)
print("사용량(시작 + 이어서):", METER.line(mark))

# %% [markdown]
# 〔대본 주입〕 `probe_guardrails`는 금지된 도구 호출을 정해진 순서로 직접 넣어 가드가 살아 있는지 확인합니다.
# 모델을 부르지 않아 토큰을 쓰지 않으므로 **하네스를 고칠 때마다** 돌릴 수 있습니다.

# %%
probe = h.probe_guardrails(ws.prepare_workspace(TMP / "s8_probe"), scripted("끝"))
for key, value in probe.items():
    print(f"{key:<20} {value}")

# %% [markdown]
# ## 이 노트북이 실제로 쓴 양
#
# 아래 숫자는 이 노트북을 한 번 실행하면서 OpenAI 응답의 `usage` 값을 더한 것이고, 시간은 호출마다 실제로 잰 것입니다.
# 금액은 적지 않습니다. 단가는 모델과 시기에 따라 바뀌므로, 필요하면 그날의 가격표 단가를 토큰 수에 곱하세요.

# %%
print(METER.line())
runs = len([c for c in METER.calls if c["role"] == "main"])
print(f"실제 모델로 돌린 검수: 4번(그대로 승인 · 고쳐 승인 · 거절 · 세션 API) — 주 에이전트 호출 {runs}회, 한 번에 평균 {METER.since()['input_tokens'] // 4:,} 입력 토큰")
slow = sorted(METER.calls, key=lambda c: -c["latency_ms"])[:3]
print("가장 오래 걸린 호출 세 개:", ", ".join(f"{c['role']} {c['latency_ms'] / 1000:.1f}초(출력 {c['output_tokens']} 토큰)" for c in slow))

# %% [markdown]
# 입력 토큰이 출력 토큰보다 훨씬 많습니다. 에이전트는 도구를 한 번 부를 때마다 **그때까지의 대화 전체와 하네스가 붙인 긴 시스템 프롬프트를 다시 보내기** 때문입니다.
# 가장 오래 걸린 호출은 보고서나 마지막 답처럼 글을 길게 쓰는 호출이었습니다. 다만 지연은 출력 길이뿐 아니라 그때그때의 API 응답 속도에도 좌우되므로,
# 한 번의 실측으로 단정하지 않습니다. 여러 번 재서 비교하는 방법은 Unit 11에서 다룹니다.
#
# ## 실제 모델을 쓰면서 달라지는 것과 그대로인 것
#
# | | 실제 모델을 쓰면 | 그래서 이 미션은 |
# |---|---|---|
# | 도구 호출 순서 | 실행마다 조금 달라질 수 있음 | 지시문과 스킬 문서에 순서를 적고, 검사는 "보고서가 수정본 요청보다 먼저" 같은 **전후 관계**만 봄 |
# | 보고서·답의 문장 | 실행마다 다름 | 문장이 아니라 **머리말 · 큐 번호 · 규칙 ID · 원문 없음**을 검사 |
# | 판정(위반 건수) | **그대로** — 판정은 규칙 함수(도구)가 하므로 모델을 바꿔도 15건 | 모델의 답보다 `check_subtitles` 결과를 믿음 |
# | 권한 · 승인 · 격리 | **그대로** — 모델이 무엇을 하든 하네스가 막음 | 모델은 금지된 일을 좀처럼 하지 않으므로 〔대본 주입〕으로 따로 확인 |
# | 대화 기록 | 전부 외부 API로 전송됨 | 원본 CSV 읽기 금지 + 서브에이전트 격리로 연락처 원문이 대화에 들어가지 않게 함 |
# | 비용 · 키 | 호출마다 토큰 과금 · `OPENAI_API_KEY` 필요 | 사용량을 실측해 보여 주고, 키가 없으면 바로 멈춤 |
# | 승인 대기 보관 | `InMemorySaver`(프로세스 메모리) | 운영에서는 Unit 09처럼 DB 체크포인터로 바꿔야 재시작을 넘어 남음 |

# %%
shutil.rmtree(TMP, ignore_errors=True)
print("임시 작업 폴더를 지웠습니다:", not TMP.exists())
