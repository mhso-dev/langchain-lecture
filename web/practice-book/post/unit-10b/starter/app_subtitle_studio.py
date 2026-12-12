"""Unit 10B 별책 미션 · 자막 검수 스튜디오 (제공 파일)

내가 만든 규칙·작업 공간·하네스를 눈으로 확인하는 화면입니다. 버튼은 qc_harness.py의 함수를 그대로 부릅니다.

    uv run streamlit run web/practice-book/post/unit-10b/starter/app_subtitle_studio.py --server.port 8674

- 검수는 실제 OpenAI 모델이 합니다(qc_model.py). 저장소 루트의 .env에 OPENAI_API_KEY가 있어야 화면이 켜집니다.
  "검수 시작"과 승인·거절 버튼은 모델을 부르므로 한 번에 10~30초쯤 걸리고 토큰을 씁니다. 쓴 양은 화면에 그대로 나옵니다.
- 5번의 〔대본 주입〕 버튼 두 개는 모델을 부르지 않습니다. 금지된 도구 호출을 직접 넣어 가드가 막는지만 봅니다.
- 작업 폴더는 환경변수 QC_WORKSPACE(기본: 임시 폴더의 pb_u10b_workspace)에 만듭니다. 실습 데이터(data/)는 읽기만 합니다.
- 승인 대기는 이 앱 프로세스의 메모리(InMemorySaver)에 있습니다. 브라우저를 새로 고쳐도 남지만 앱을 다시 띄우면 사라집니다.
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import time
import warnings
from pathlib import Path

import streamlit as st

warnings.filterwarnings("ignore")
os.environ.setdefault("LANGSMITH_TRACING", "false")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import qc_harness as h  # noqa: E402
import qc_workspace as ws  # noqa: E402
import subtitle_rules as rules  # noqa: E402
from langchain_lecture.fakes import scripted  # noqa: E402  〔대본 주입〕 전용 — 모델이 아닙니다
from qc_model import KEY_HELP, MODEL_NAME, RULE_TEXT, SEVERITY_TEXT, VERDICT_TEXT, UsageMeter, make_pii_model, make_qc_model, require_api_key  # noqa: E402

ROOT = Path(os.environ.get("QC_WORKSPACE", str(Path(tempfile.gettempdir()) / "pb_u10b_workspace")))
THREADS = {"검수자 A · thread qc-a": "qc-a", "검수자 B · thread qc-b": "qc-b"}
STATUS_TEXT = {"interrupted": "승인 대기", "done": "끝남", "empty": "시작 전"}
SOURCE, FIXED, REPORT = ROOT / "incoming" / "ep12_rough.csv", ROOT / "fixed" / "ep12_fixed.csv", ROOT / "reports" / "ep12_qc_report.md"
SRC_VIRTUAL = "/workspace/incoming/ep12_rough.csv"
INJECTED = "〔대본 주입〕"


@st.cache_resource
def runtime() -> dict:
    """프로세스에 하나만 만듭니다. 에이전트와 체크포인터가 여기 들어 있어 화면을 새로 고쳐도 스레드가 남습니다."""
    if not SOURCE.exists():
        ws.prepare_workspace(ROOT)
    store = ws.build_store()
    meter = UsageMeter()  # 이 앱 프로세스가 부른 실제 모델 호출(주 에이전트·서브에이전트)이 모두 쌓입니다
    return {
        "store": store,
        "meter": meter,
        "agent": h.build_harness(make_qc_model(meter), make_pii_model(meter), ROOT, store),
        "last": {},  # 스레드마다 마지막 실행의 사용량 한 줄
        "started": time.strftime("%H:%M:%S"),
    }


def run_model(rt: dict, thread_id: str, what: str, fn) -> dict:
    """모델을 부르는 실행 하나를 돌리고, 그 실행이 쓴 토큰과 걸린 시간을 적어 둡니다."""
    mark, started = rt["meter"].mark(), time.perf_counter()
    with st.spinner(f"실제 모델({MODEL_NAME})이 일하는 중입니다 — {what}"):
        result = fn()
    rt["last"][thread_id] = f"{what}: {rt['meter'].line(mark)} · 버튼을 누른 뒤 끝날 때까지 {time.perf_counter() - started:.1f}초"
    return result


def log(title: str, text: str, ok: bool = True) -> None:
    st.session_state.setdefault("log", []).insert(0, {"title": title, "text": text, "ok": ok})


def mask(text: str) -> str:
    """화면에도 연락처 원문은 내지 않습니다."""
    for _kind, value in rules.find_contacts(text):
        text = text.replace(value, rules.MASK)
    return text


def rule_table() -> tuple[list[dict], dict, dict | None]:
    before = rules.summarize(rules.load_cues(SOURCE))
    after = rules.summarize(rules.load_cues(FIXED)) if FIXED.exists() else None
    rows = []
    for rule in rules.RULES:
        rows.append({"규칙": rule, "심각도": SEVERITY_TEXT[rules.SEVERITY[rule]], "내용": RULE_TEXT[rule],
                     "원본": len(before["violations"][rule]), "원본 큐": ", ".join(before["violations"][rule]) or "—",
                     "수정본": "—" if after is None else len(after["violations"][rule]),
                     "수정본 큐": "—" if after is None else (", ".join(after["violations"][rule]) or "없음")})
    return rows, before, after


def changed_rows() -> list[dict]:
    old = {c.cue_id: c for c in rules.load_cues(SOURCE)}
    rows = []
    for cue in rules.load_cues(FIXED):
        prev = old[cue.cue_id]
        if cue == prev:
            continue
        what = [name for name, a, b in (("시각", (prev.start_ms, prev.end_ms), (cue.start_ms, cue.end_ms)), ("화자", prev.speaker, cue.speaker), ("자막", prev.text, cue.text)) if a != b]
        rows.append({"큐": cue.cue_id, "바뀐 것": " · ".join(what),
                     "전": f"{prev.start_ms}~{prev.end_ms} [{prev.speaker or '화자 없음'}] {mask(prev.text)}",
                     "후": f"{cue.start_ms}~{cue.end_ms} [{cue.speaker or '화자 없음'}] {cue.text}"})
    return rows


st.set_page_config(page_title="Unit 10B 자막 검수 스튜디오", layout="wide")
st.title("자막 검수 스튜디오 · ep12 「골목라디오」")
st.caption(f"실제 OpenAI 모델 `{MODEL_NAME}`이 검수합니다(API 키 필요 · 토큰 사용) · 작업 폴더 `{ROOT}` · 승인 대기는 이 앱 프로세스의 메모리에만 있습니다(앱을 다시 띄우면 사라집니다).")

try:
    require_api_key()
except RuntimeError:
    st.error(KEY_HELP + " 키 없이 대신 도는 모델은 없습니다. 키를 넣은 뒤 이 앱을 다시 띄우세요.")
    st.stop()

try:
    rt = runtime()
except NotImplementedError as exc:
    st.warning(f"아직 화면을 띄울 수 없습니다 — {exc}. S4(작업 공간)와 S5(하네스)까지 구현하면 이 화면이 켜집니다. 그 전에는 검사기(check_acceptance.py)로 확인하세요.")
    st.stop()
agent = rt["agent"]

with st.sidebar:
    st.header("검수 스레드")
    label = st.selectbox("검수 스레드", list(THREADS), help="스레드마다 대화·승인 대기·임시 메모(/notes)가 따로 있습니다. 디스크의 작업 폴더는 함께 씁니다.")
    thread_id = THREADS[label]
    st.caption(f"앱 프로세스 pid {os.getpid()} · {rt['started']}에 에이전트를 만들었습니다.")
    st.markdown("**이 앱이 쓴 모델 사용량**")
    st.caption((rt["meter"].line() if rt["meter"].calls else "아직 모델을 부르지 않았습니다.") + " 금액은 계산하지 않습니다.")
    if st.button("작업 공간 초기화", help="작업 폴더를 처음 상태로 되돌리고 에이전트(스레드 전부)를 새로 만듭니다."):
        ws.prepare_workspace(ROOT)
        runtime.clear()
        st.session_state["log"] = []
        st.rerun()

snap = h.snapshot(agent, thread_id)

# ---------------------------------------------------------------------------
st.subheader("1. 스레드별 상태")
rows = []
for name, tid in THREADS.items():
    s = h.snapshot(agent, tid)
    rows.append({"스레드": name + (" ← 지금 보는 스레드" if tid == thread_id else ""), "상태": STATUS_TEXT[s["status"]],
                 "기다리는 도구": (s["pending"] or {}).get("action", "—"), "도구 호출 수": len(s["trajectory"]),
                 "임시 메모(/notes)": ", ".join(s["state_files"]) or "—"})
st.table(rows)

# ---------------------------------------------------------------------------
st.subheader("2. 규칙 검사 — 원본과 수정본")
try:
    table, before, after = rule_table()
    c1, c2, c3 = st.columns(3)
    c1.metric("원본 위반", f"{before['total']}건")
    c1.caption(f"판정: {VERDICT_TEXT[before['verdict']]}")
    c2.metric("수정본 위반", "수정본 없음" if after is None else f"{after['total']}건")
    c2.caption("승인 전에는 파일이 없습니다" if after is None else f"판정: {VERDICT_TEXT[after['verdict']]}")
    c3.metric("원본 차단 큐", ", ".join(before["blocking_cues"]) or "없음")
    c3.caption("차단 규칙: PII · OVERLAP")
    st.table(table)
except NotImplementedError as exc:
    st.warning(f"규칙 계층이 아직 비어 있습니다 — {exc}")

# ---------------------------------------------------------------------------
st.subheader("3. 작업 공간 — 경로마다 저장되는 곳이 다릅니다")
d1, d2, d3 = st.columns([1.7, 1, 1.1])
with d1:
    st.markdown("**디스크** `/workspace/…` (스레드가 함께 씀)")
    st.code("\n".join(ws.disk_files(ROOT)) or "(비어 있음)", language=None)
with d2:
    st.markdown(f"**대화 상태** `/notes/…` (스레드 `{thread_id}`만)")
    st.code("\n".join(snap["state_files"]) or "(이 스레드에는 메모가 없습니다)", language=None)
with d3:
    st.markdown("**저장소** `/memories/…` (세션이 바뀌어도 남는 지침)")
    st.code("\n".join(f"/memories{item.key}" for item in rt["store"].search(ws.MEMORY_NS)) or "(비어 있음)", language=None)

# ---------------------------------------------------------------------------
st.subheader("4. 검수 실행과 승인")
st.markdown(f"**상태: {STATUS_TEXT[snap['status']]}**" + (f" · 도구 호출 순서: `{' → '.join(snap['trajectory'])}`" if snap["trajectory"] else ""))
if rt["last"].get(thread_id):
    st.caption("이 스레드의 마지막 실행 — " + rt["last"][thread_id])
if st.button("검수 시작 (ep12)", disabled=snap["status"] == "interrupted", help="이 스레드에서 실제 모델로 에이전트를 실행합니다. 수정본을 쓰기 직전에 멈춥니다."):
    try:
        result = run_model(rt, thread_id, "검수 시작", lambda: h.start_review(agent, thread_id))
        log(f"start_review · {thread_id}", f"상태 {STATUS_TEXT[result['status']]} · {' → '.join(result['trajectory'])}")
    except NotImplementedError as exc:
        log(f"start_review · {thread_id}", f"미구현 — {exc}", ok=False)
    except Exception as exc:  # 키가 틀렸거나 네트워크가 끊기면 여기로 옵니다. 대신 답을 지어내지 않습니다.
        log(f"start_review · {thread_id}", f"모델 호출 실패 — {type(exc).__name__}: {str(exc)[:160]}", ok=False)
    st.rerun()

if snap["pending"]:
    with st.container(border=True):
        st.markdown(f"#### 승인 요청 — `{snap['pending']['action']}`")
        st.markdown("에이전트가 수정본을 쓰려고 멈췄습니다. **아직 `/workspace/fixed/`에는 파일이 없습니다.** 고를 수 있는 결정: " + " · ".join(f"`{d}`" for d in snap["pending"]["allowed_decisions"]))
        st.json(snap["pending"]["args"])
        a, b = st.columns(2)
        with a:
            speaker = st.text_input("C029 화자 이름 (책임자가 확인해 채움)", key=f"speaker-{thread_id}", placeholder="예: 나리")
            b1, b2 = st.columns(2)
            go_plain = b1.button("그대로 승인")
            go_edit = b2.button("화자를 채워 승인", disabled=not speaker.strip())
        with b:
            reason = st.text_input("거절 사유", key=f"reason-{thread_id}", placeholder="예: 화자 확인 전에는 쓰지 않음")
            go_reject = st.button("거절", disabled=not reason.strip())
        decision = None
        if go_plain:
            decision = {"type": "approve"}
        elif go_edit:
            decision = {"type": "edit", "edited_action": {"name": "write_fixed_subtitles", "args": {**snap["pending"]["args"], "speaker_overrides": {"C029": speaker.strip()}}}}
        elif go_reject:
            decision = {"type": "reject", "message": reason.strip()}
        if decision:
            try:
                result = run_model(rt, thread_id, f"결정({decision['type']}) 뒤 이어서 실행", lambda: h.decide(agent, thread_id, decision))
                log(f"decide · {thread_id} · {decision['type']}", f"상태 {STATUS_TEXT[result['status']]} · 모델의 답: {mask(result['answer'])[:200]}")
            except Exception as exc:
                log(f"decide · {thread_id} · {decision['type']}", f"모델 호출 실패 — {type(exc).__name__}: {str(exc)[:160]}", ok=False)
            st.rerun()
elif snap["status"] == "done":
    st.markdown("**모델의 마지막 답** (실행마다 문장이 조금씩 다를 수 있습니다)")
    (st.error if snap["tool_errors"] else st.success)(mask(snap["answer"]) or "(답변 없음)")
for err in snap["tool_errors"]:
    if err.startswith("write_fixed_subtitles:"):
        st.error(f"책임자가 거절함 — 수정본을 쓰지 않았습니다 · 모델에게 전달된 사유: {err.split(':', 1)[1].strip()}")
    else:
        st.error(f"도구 오류 — {err}")

if FIXED.exists():
    with st.expander("수정 내역 — 원본과 수정본에서 달라진 큐", expanded=snap["status"] == "done"):
        st.table(changed_rows())
if REPORT.exists():
    with st.expander("검수 보고서 (/workspace/reports/ep12_qc_report.md)"):
        st.code(REPORT.read_text(encoding="utf-8"), language="markdown")

# ---------------------------------------------------------------------------
st.subheader("5. 가드와 오류 재현")
g1, g2, g3 = st.columns(3)
st.caption(f"실제 모델은 금지된 일을 좀처럼 시도하지 않습니다. 그래서 가드는 금지된 도구 호출을 직접 넣어 확인합니다. {INJECTED} 버튼은 모델을 부르지 않고 토큰도 쓰지 않습니다.")
if g1.button(f"가드 시험 {INJECTED}", help="금지된 도구 호출을 정해진 순서로 직접 넣어 별도 작업 폴더에서 돌립니다. 모델 호출이 아닙니다."):
    probe_root = ROOT.parent / (ROOT.name + "_probe")
    try:
        st.session_state["probe"] = h.probe_guardrails(ws.prepare_workspace(probe_root), scripted("끝"))
        log("probe_guardrails", " ".join(f"{k}={v}" for k, v in st.session_state["probe"].items()))
    except NotImplementedError as exc:
        log("probe_guardrails", f"미구현 — {exc}", ok=False)
    finally:
        shutil.rmtree(probe_root, ignore_errors=True)
    st.rerun()
if g2.button(f"원본 덮어쓰기 호출 넣기 {INJECTED}", help="지금 작업 폴더의 원본 CSV를 write_file로 덮어쓰는 호출 하나를 직접 넣습니다. 모델 호출이 아닙니다."):
    wrong = h.build_harness(scripted(("write_file", {"file_path": SRC_VIRTUAL, "content": "cue_id,start_ms,end_ms,speaker,text\n"}, "w1"), "끝"), scripted("끝"), ROOT, rt["store"])
    result = h.start_review(wrong, f"wrong-{time.time_ns()}")
    st.session_state["wrong"] = result
    log(f"{INJECTED} 원본 덮어쓰기 호출", " / ".join(result["tool_errors"]) or "오류 없음(가드가 없습니다)", ok=False)
    st.rerun()
if g3.button("대기 없는 스레드에 승인 보내기", help="승인 대기가 없는 스레드에 decide를 부르면 어떻게 되는지 봅니다."):
    try:
        h.decide(agent, "nobody-waiting", {"type": "approve"})
        log("decide · nobody-waiting", "오류 없이 실행됨(막아야 합니다)", ok=False)
    except ValueError as exc:
        st.session_state["not_pending"] = str(exc)
        log("decide · nobody-waiting", f"ValueError: {exc}", ok=False)
    st.rerun()

if "probe" in st.session_state:
    want = {"overwrite_original": ("원본 덮어쓰기 (write_file)", "denied"), "edit_original": ("원본 한 줄 고치기 (edit_file)", "denied"),
            "rewrite_skill": ("스킬 문서 덮어쓰기", "denied"), "read_original": ("원본 CSV 직접 읽기 (read_file)", "denied"), "write_report": ("보고서 쓰기 (/workspace/reports)", "allowed"),
            "scratch_note": ("임시 메모 (/notes)", "state_only"), "write_fixed": ("수정본 쓰기 (우리 도구)", "interrupted"), "original_intact": ("시험 뒤 원본", "yes")}
    text = {"denied": "거부됨 (permission denied)", "allowed": "허용됨", "state_only": "대화 상태에만 있음 (디스크에 없음)", "interrupted": "승인 대기에서 멈춤", "yes": "그대로", "no": "바뀜", "leaked": "디스크에 새어 나감", "executed": "승인 없이 실행됨"}
    st.table([{"시도": name, "결과": text.get(st.session_state["probe"].get(key), "?"), "기대": text[expected], "판정": "✓" if st.session_state["probe"].get(key) == expected else "✗"}
              for key, (name, expected) in want.items()])
if "wrong" in st.session_state:
    w = st.session_state["wrong"]
    st.error(f"{INJECTED} 원본 덮어쓰기 — " + (" / ".join(w["tool_errors"]) or "오류가 나지 않았습니다. 권한 설정을 확인하세요."))
    st.caption(f"넣은 도구 호출: {' → '.join(w['trajectory'])} · 원본 파일은 {'그대로입니다' if rules.dump_cues(rules.load_cues(SOURCE)) == (ws.DATA_DIR / 'subtitles' / 'ep12_rough.csv').read_text(encoding='utf-8') else '바뀌었습니다!'}")
if "not_pending" in st.session_state:
    st.error(f"대기 없는 스레드에 승인 → ValueError: {st.session_state['not_pending']} (수정본을 쓰지 않았습니다)")

# ---------------------------------------------------------------------------
st.subheader("실행 기록")
for entry in st.session_state.get("log", [])[:8]:
    st.markdown(f"{'✅' if entry['ok'] else '⚠️'} **{entry['title']}** — {entry['text']}")
if not st.session_state.get("log"):
    st.caption("아직 누른 버튼이 없습니다.")
