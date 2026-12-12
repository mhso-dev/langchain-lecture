"""Unit 12 별책 미션 · 인수인계 보드 (제공 파일)

내가(또는 코딩 에이전트가) 구현한 board/domain.py · board/store.py · board/briefing.py 위에서 도는 화면입니다.

    uv run streamlit run web/practice-book/post/unit-12/starter/app_handover_board.py --server.port 8676

- 보드의 항목 · 이력 · 저장된 브리핑은 모두 SQLite 파일에서 읽은 것입니다.
- '3. 인수 브리핑'은 **실제 OpenAI 모델**이 씁니다(board/brief_model.py). API 키가 꼭 필요하고, 키가 없으면 화면이 안내만 띄우고 멈춥니다.
  모델의 글은 briefing.validate_brief를 통과해야 저장되고, 화면에는 그때의 모델 이름 · 토큰 수 · 실제로 잰 응답 대기 시간이 같이 보입니다(금액 없음).
  모델 호출이 실패하거나 브리핑이 거절되면 그 사실을 그대로 보여 줍니다. 미리 써 둔 문장으로 대신하지 않습니다.
- 데이터베이스 파일은 BOARD_DB 환경변수(기본: 임시 폴더의 pb_u12_board.db)에 둡니다. 앱을 다시 띄워도 남습니다.
- '오늘'은 실습 데이터에 맞춰 2027-04-08로 고정합니다(BOARD_TODAY로 바꿀 수 있음). 이력의 날짜도 이 날짜로 적고, 시각만 실제 시각을 씁니다.
"""

from __future__ import annotations

import os
import sys
import tempfile
import threading
from datetime import date, datetime
from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

from board import brief_model, briefing, domain  # noqa: E402
from board.store import BoardError, BoardStore  # noqa: E402

DB_PATH = Path(os.environ.get("BOARD_DB", str(Path(tempfile.gettempdir()) / "pb_u12_board.db")))
TODAY = date.fromisoformat(os.environ.get("BOARD_TODAY", "2027-04-08"))
NOTES = sorted(p.stem for p in (domain.DATA_DIR / "handover").glob("*.md"))
ROLES = {"u_desk_haneul": "데스크", "u_sched_taeyang": "편성", "u_mgr_bora": "매니저", "u_caption_sol": "자막"}
STATE_LABEL = {"none": "⚠ 기한 미정", "overdue": "⏰ 기한 지남", "ok": "진행 중", "done": "✔ 완료"}
ACTION_LABEL = {"created": "등록", "carried": "이어 붙임", "due": "기한 변경", "completed": "완료", "complete_denied": "완료 거절", "acked": "인수 확인",
                "briefed": "브리핑 저장", "brief_rejected": "브리핑 거절"}
PRIORITY_LABEL = {"지금": "🔴 지금", "오늘": "🟡 오늘", "나중": "⚪ 나중"}


def NB(text: str) -> str:
    """표의 좁은 칸에서 낱말이 꺾이지 않게 빈칸은 줄바꿈 없는 빈칸(U+00A0)으로 바꾸고 글자 사이에 줄바꿈 금지 문자(U+2060)를 넣습니다."""
    return "\u2060".join(str(text).replace(" ", "\u00a0"))


def log(title: str, text: str, ok: bool = True) -> None:
    st.session_state.setdefault("log", []).insert(0, {"title": title, "text": text, "ok": ok})


@st.cache_resource
def open_store() -> BoardStore:
    return BoardStore(DB_PATH, clock=lambda: f"{TODAY.isoformat()}T{datetime.now():%H:%M:%S}")


def attempt(title: str, fn, *args) -> None:
    """저장소를 부르고, 거절(BoardError)과 미구현을 화면 기록에 남깁니다."""
    try:
        out = fn(*args)
        if isinstance(out, dict):      # complete()가 돌려준 항목
            log(title, f"기록됨 — {out['key']} 상태 {out['status']} · 완료자 {out['done_by']} · {out['done_at'][11:16]}")
        elif isinstance(out, int):     # add_item()이 돌려준 항목 번호
            log(title, f"등록됨 — 항목 번호 {out}")
        else:
            log(title, "기록됨")
    except BoardError as exc:
        log(title, f"거절 — {exc.code}", ok=False)
    except NotImplementedError as exc:
        log(title, f"아직 구현하지 않았습니다 — {exc}", ok=False)


st.set_page_config(page_title="Unit 12 인수인계 보드", layout="wide")
st.title("인수인계 보드 · 달빛미디어센터")
st.caption(f"미결 항목만 모아 봅니다. 오늘은 {TODAY.isoformat()}(실습 데이터 기준)입니다. 항목과 이력은 SQLite 파일에서 읽고, 인수 브리핑은 실제 OpenAI 모델({brief_model.MODEL_NAME})이 씁니다.")

try:
    brief_model.require_api_key()
except RuntimeError as exc:
    st.error(f"{exc}\n\n이 화면은 실제 모델로 인수 브리핑을 만듭니다. 키 없이 도는 대체 모델이나 미리 써 둔 브리핑은 없습니다.")
    st.stop()
meter: brief_model.UsageMeter = st.session_state.setdefault("meter", brief_model.UsageMeter())

try:
    store = open_store()
    staff = store.staff
    names = {uid: f"{name} · {ROLES.get(uid, '')}" for name, uid in staff.items()}
    rows = store.board(TODAY)
    notes = store.notes()
except NotImplementedError as exc:
    st.warning(f"아직 구현하지 않은 단계가 있습니다 — {exc}")
    st.stop()

with st.sidebar:
    st.header("사용자")
    user = st.selectbox("지금 사용자", list(names), format_func=names.get)
    st.caption("로그인 대신 사용자 ID를 고릅니다(운영 조건).")
    counts = store.counts()
    st.markdown(f"**저장소** `{DB_PATH.name}`  \n미결 {counts['open']} · 완료 {counts['done']} · 이력 {counts['events']}줄 · 글 {counts['notes']}건")
    total = meter.since(0)
    st.markdown(f"**이 화면이 쓴 모델 사용량**  \n호출 {total['model_calls']}회 · 입력 {total['input_tokens']:,} / 출력 {total['output_tokens']:,} 토큰  \n응답 대기 {total['latency_ms'] / 1000:.1f}초(실측)")
    st.caption("브라우저를 새로 열면 0부터 다시 셉니다. 저장된 브리핑의 사용량은 보드 파일에 남습니다. 금액은 계산하지 않습니다.")
    st.caption("아래 버튼은 데이터베이스 파일을 지우고 새로 만듭니다(실습용).")
    if st.button("보드 초기화"):
        store.close()
        open_store.clear()
        for suffix in ("", "-wal", "-shm"):
            Path(str(DB_PATH) + suffix).unlink(missing_ok=True)
        st.session_state.clear()
        st.rerun()

last = (st.session_state.get("log") or [None])[0]
if last:
    (st.success if last["ok"] else st.error)(f"방금 한 일 · {last['title']} — {last['text']}")

# ---------------------------------------------------------------------------
st.subheader("1. 인수인계 글")
c1, c2 = st.columns([1, 2.2])
with c1:
    if st.button("인수인계 글 5건 가져오기"):
        total = {"created": 0, "carried": 0, "skipped_done": 0, "already": 0}
        try:
            for name in NOTES:
                text = (domain.DATA_DIR / "handover" / f"{name}.md").read_text(encoding="utf-8")
                result = store.import_note(domain.parse_note(text, name), user)
                total["already"] += result["already_imported"]
                for key in ("created", "carried", "skipped_done"):
                    total[key] += result[key]
            log("글 가져오기", f"새 항목 {total['created']} · 이어 붙임 {total['carried']} · 완료라 건너뜀 {total['skipped_done']} · 이미 가져온 글 {total['already']}")
        except (BoardError, NotImplementedError) as exc:
            log("글 가져오기", f"실패 — {exc}", ok=False)
        st.rerun()
    pending = [n["note"] for n in notes if not n["acked_by"]]
    if notes:
        target = st.selectbox("확인할 글", [n["note"] for n in notes])
        if st.button("받았습니다"):
            attempt(f"인수 확인 · {target} · {names[user]}", store.ack_note, target, user)
            st.rerun()
with c2:
    if notes:
        if pending:
            st.warning(f"확인하지 않은 인수인계 {len(pending)}건")
        st.table([{"글": n["note"], "작성": names.get(n["author"], n["author"]), "받는 사람": names.get(n["receiver"], n["receiver"]),
                   "인수 확인": f"✔ {names.get(n['acked_by'], n['acked_by'])} · {n['acked_at'][11:16]}" if n["acked_by"] else "— 확인 안 함"} for n in notes])
    else:
        st.caption("아직 가져온 글이 없습니다.")

# ---------------------------------------------------------------------------
st.subheader("2. 보드")
by_state = {state: [r for r in rows if r["due_state"] == state] for state in STATE_LABEL}
m1, m2, m3, m4 = st.columns(4)
m1.metric("미결", f"{len(rows) - len(by_state['done'])}건")
m2.metric("기한 미정", f"{len(by_state['none'])}건")
m3.metric("기한 지남", f"{len(by_state['overdue'])}건")
m4.metric("완료", f"{len(by_state['done'])}건")
if by_state["none"]:
    st.warning(f"기한 미정 {len(by_state['none'])}건 — 담당자와 기한을 정해 주세요: " + ", ".join(r["key"] for r in by_state["none"]))
if by_state["overdue"]:
    st.error(f"기한 지남 {len(by_state['overdue'])}건: " + ", ".join(f"{r['key']}({r['due']})" for r in by_state["overdue"]))
if rows:
    st.table([{"상태": NB(STATE_LABEL[r["due_state"]]), NB("대표 번호"): NB(r["key"]), "내용": r["text"][:64], "담당자": NB(names.get(r["owner"], r["owner"])), "기한": NB(r["due"] or "—"),
               "연결 번호": ", ".join(NB(ref) for ref in r["refs"]) or "—", NB("되풀이"): NB(f"{r['seen_count']}회") if r["seen_count"] > 1 else "",
               NB("완료"): NB(f"{names.get(r['done_by'], r['done_by'])} · {r['done_at'][11:16]}") if r["done_by"] else ""} for r in rows])
else:
    st.caption("보드가 비어 있습니다. 위에서 인수인계 글을 가져오세요.")

# ---------------------------------------------------------------------------
st.subheader("3. 인수 브리핑 (실제 모델)")
open_rows = [r for r in rows if r["status"] == "open"]
g1, g2 = st.columns([1, 2.6])
with g1:
    if st.button("인수 브리핑 만들기 (실제 모델)", disabled=not open_rows):
        mark = meter.mark()
        try:
            with st.spinner(f"{brief_model.MODEL_NAME}에게 미결 {len(open_rows)}건의 브리핑을 받는 중…"):
                made = briefing.write_brief(store, TODAY, user, meter=meter)
            log(f"인수 브리핑 · {names[user]}", f"저장됨 — 브리핑 {made['id']} · 항목 {len(made['items'])}건 · 모델에 물은 횟수 {made['attempts']} · {brief_model.usage_line(made['usage'])}")
        except BoardError as exc:
            log(f"인수 브리핑 · {names[user]}", f"거절 — {exc} · 저장하지 않음 · {meter.line(mark)}", ok=False)
        except NotImplementedError as exc:
            log("인수 브리핑", f"아직 구현하지 않았습니다 — {exc}", ok=False)
        except Exception as exc:  # 모델 호출 실패(네트워크 · 한도 · 키 오류)는 그대로 보여 주고, 다른 글로 대신하지 않습니다
            log("인수 브리핑", f"모델 호출 실패 — {type(exc).__name__}: {str(exc)[:200]} · 저장하지 않음", ok=False)
        st.rerun()
    st.caption("모델에는 열려 있는 항목의 가린 글만 보냅니다. 모델은 보드를 바꿀 수 없고, 검증을 통과한 글만 저장됩니다.")
with g2:
    try:
        brief = store.latest_brief()
    except NotImplementedError:
        brief = None
    if brief is None:
        st.caption("아직 저장된 브리핑이 없습니다. 글을 가져온 뒤 왼쪽 버튼을 누르세요.")
    else:
        if open_rows and brief["board_sha"] != briefing.board_sha(rows):
            st.warning("이 브리핑을 만든 뒤 보드가 바뀌었습니다(항목 · 기한 · 완료). 아래 글은 그때의 보드 기준입니다 — 다시 만드세요.")
        st.markdown(f"**{brief['headline']}**")
        st.table([{NB("우선"): NB(PRIORITY_LABEL.get(i["priority"], i["priority"])), NB("대표 번호"): NB(i["key"]), "요약": i["summary"], "다음 할 일": i["next_action"]}
                  for i in sorted(brief["items"], key=lambda i: brief_model.PRIORITIES.index(i["priority"]))])
        st.caption(f"브리핑 {brief['id']} · {names.get(brief['by'], brief['by'])} · {brief['at'][5:16].replace('T', ' ')} · {brief_model.usage_line(brief['usage'])} · 보드 지문 {brief['board_sha']}")

# ---------------------------------------------------------------------------
st.subheader("4. 항목 처리")
if rows:
    keys = {r["key"]: r for r in rows}
    left, right = st.columns([1, 1.3])
    with left:
        key = st.selectbox("항목", sorted(keys), key="item_key")  # 보드 순서가 바뀌어도 고른 항목이 풀리지 않게 번호순으로 둡니다
        item = keys[key]
        st.caption(f"담당자 {names.get(item['owner'], item['owner'])} · 상태 {STATE_LABEL[item['due_state']]} · 지금 사용자 {names[user]}")
        due = st.text_input("기한 (YYYY-MM-DD)", value=item["due"] or "")
        b1, b2 = st.columns(2)
        if b1.button("기한 저장"):
            attempt(f"기한 · {key} → {due or '기한 미정'}", store.set_due, item["id"], due or None, user)
            st.rerun()
        if b2.button("완료 처리"):
            attempt(f"완료 · {key} · {names[user]}", store.complete, item["id"], user)
            st.rerun()
        if st.button("완료를 동시에 두 번 누르기 (재현)"):
            other = BoardStore(DB_PATH, clock=store.clock)
            gate, results = threading.Barrier(2), []

            def press(s: BoardStore) -> None:
                gate.wait()
                try:
                    s.complete(item["id"], user)
                    results.append("기록됨")
                except BoardError as exc:
                    results.append(f"거절({exc.code})")

            threads = [threading.Thread(target=press, args=(s,)) for s in (store, other)]
            [t.start() for t in threads]
            [t.join() for t in threads]
            other.close()
            log(f"동시 완료 · {key} · {names[user]}", " / ".join(sorted(results)), ok="기록됨" in results)
            st.rerun()
    with right:
        st.markdown(f"**이력 · {key}**")
        st.table([{"시각": e["at"][5:16].replace("T", " "), "누가": names.get(e["actor"], e["actor"]), "무엇": ACTION_LABEL.get(e["action"], e["action"]), "내용": e["detail"]} for e in store.history(item["id"])])
else:
    st.caption("항목이 생기면 기한을 정하고 완료할 수 있습니다.")

# ---------------------------------------------------------------------------
st.subheader("5. 급한 항목 직접 올리기")
f1, f2, f3, f4 = st.columns([2.4, 1, 1, 0.8])
new_text = f1.text_input("내용", placeholder="예: 권민재 팀장 010-0000-0201 로 반납 독촉")
new_owner = f2.selectbox("담당자", list(names), format_func=names.get)
new_due = f3.text_input("기한 (없어도 됨)", key="new_due")
f4.write("")
if f4.button("올리기"):
    attempt(f"직접 등록 · {names[new_owner]}", store.add_item, new_text, new_owner, new_due or None, user)
    st.rerun()
st.caption("연락처(전화번호·메일)는 저장하기 전에 가립니다. 원문은 데이터베이스에 남지 않습니다.")

# ---------------------------------------------------------------------------
st.subheader("실행 기록")
for entry in st.session_state.get("log", [])[:8]:
    st.markdown(f"{'✅' if entry['ok'] else '⛔'} **{entry['title']}** — {entry['text']}")
if not st.session_state.get("log"):
    st.caption("아직 누른 버튼이 없습니다.")
