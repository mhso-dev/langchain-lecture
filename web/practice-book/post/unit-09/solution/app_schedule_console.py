"""Unit 09 별책 미션 · 편성 책임자 승인 콘솔 (Streamlit, 제공 파일)

이 화면은 에이전트를 직접 부르지 않습니다. 켜져 있는 API 서버(schedule_api.py)에 HTTP로 요청하는 '클라이언트'입니다.
그래서 화면을 껐다 켜도, 서버를 재시작해도 승인 대기가 남아 있습니다(상태는 PostgreSQL에 있습니다).
모델은 서버 안에서 돕니다. 서버가 실제 OpenAI 모델을 부르고, 이 화면은 서버가 응답에 실어 준 실제 사용량(토큰·응답 대기)만 보여 줍니다.

실행 (저장소 루트에서, 터미널 2개):
    uv run uvicorn schedule_api:app --app-dir web/practice-book/post/unit-09/solution --port 18090
    uv run streamlit run web/practice-book/post/unit-09/solution/app_schedule_console.py --server.port 8672
"""

from __future__ import annotations

import json
import os

import httpx
import streamlit as st

API = os.environ.get("PB_U09_API", "http://127.0.0.1:18090")
USERS = {
    "설태양 · 편성 담당(scheduler)": "u_sched_taeyang",
    "남보라 · 편성 책임자(manager)": "u_mgr_bora",
    "표유나 · 청춘뉴스팀 팀장(lead)": "u_yuna",
    "(헤더 없이 요청)": "",
}

st.set_page_config(page_title="편성 변경 승인 콘솔", page_icon="📺", layout="wide")


def call(method: str, path: str, user_id: str, **kwargs) -> tuple[int, object]:
    """API를 부르고 (상태 코드, 본문)을 돌려줍니다. 오류도 숨기지 않고 그대로 보여 줍니다."""
    headers = {"X-User-Id": user_id} if user_id else {}
    try:
        res = httpx.request(method, f"{API}{path}", headers=headers, timeout=120, **kwargs)
    except httpx.HTTPError as exc:
        return 0, {"detail": {"code": "API_DOWN", "message": f"API 서버에 연결할 수 없습니다: {exc.__class__.__name__}"}}
    return res.status_code, res.json()


def stream_review(thread_id: str, user_id: str) -> list[dict]:
    """SSE 스트림을 끝까지 읽어 프레임 목록으로 돌려줍니다."""
    frames = []
    with httpx.stream("POST", f"{API}/api/reviews/{thread_id}/stream", headers={"X-User-Id": user_id}, timeout=120) as res:
        if res.status_code != 200:
            res.read()
            return [{"type": "error", "status": res.status_code, **res.json().get("detail", {})}]
        for line in res.iter_lines():
            if line.startswith("data: "):
                frames.append(json.loads(line[6:]))
    return frames


def show_error(status: int, body: object) -> None:
    detail = body.get("detail", {}) if isinstance(body, dict) else {}
    if isinstance(detail, list):
        detail = {"code": "VALIDATION", "message": "요청 형식이 계약과 다릅니다."}
    st.error(f"HTTP {status} · {detail.get('code', '')} · {detail.get('message', body)}")


with st.sidebar:
    st.title("📺 편성 변경 승인 콘솔")
    label = st.selectbox("사용자", list(USERS), help="요청 헤더 X-User-Id에 들어가는 값입니다.")
    user_id = USERS[label]
    st.caption(f"X-User-Id = `{user_id or '(없음)'}`")
    status, health = call("GET", "/health", user_id)
    if status == 200:
        st.success(f"API 연결됨 · 스키마 `{health['schema']}` · 실제 모델 `{health['model']}`")
        st.caption(f"편성 {health['slots']} · 요청 {health['change_requests']} · 변경 기록 {health['audit_log']} · 심사 스레드 {health['review_threads']}")
    else:
        st.error("API 서버가 꺼져 있습니다. 위 실행 명령으로 먼저 켜세요.")
    if st.button("처음 상태로 되돌리기", help="편성 책임자만 가능합니다(POST /api/admin/reset)."):
        code, body = call("POST", "/api/admin/reset", user_id)
        st.session_state.pop("frames", None)
        st.session_state.pop("thread_id", None)
        st.session_state["notice"] = (code, body)
        st.rerun()
    code, used = call("GET", "/api/usage", user_id)
    if code == 200:
        chat, emb = used["chat"], used["embedding"]
        st.markdown("**서버가 켜진 뒤 실제 사용량**")
        st.caption(f"채팅 모델 호출 {chat['model_calls']}회 · 입력 {chat['input_tokens']:,} / 출력 {chat['output_tokens']:,} 토큰 · "
                   f"응답 대기 {chat['latency_ms'] / 1000:.1f}초  \n임베딩 호출 {emb['calls']}회 · 입력 {emb['input_tokens']:,} 토큰")
    st.caption("토큰 수는 OpenAI 응답의 usage 값, 대기 시간은 서버가 잰 값입니다. 금액은 계산하지 않습니다.")

notice = st.session_state.pop("notice", None)
if notice:
    if notice[0] == 200:
        st.success("처음 상태로 되돌렸습니다.")
    else:
        show_error(*notice)

left, right = st.columns([5, 5], gap="large")

with left:
    st.subheader("변경 요청")
    code, requests = call("GET", "/api/change-requests", user_id)
    if code != 200:
        show_error(code, requests)
        requests = []
    pending_ids = [r["cr_id"] for r in requests if r["status"] == "pending"]
    if requests:
        st.dataframe([{k: r[k] for k in ("cr_id", "kind", "status", "decided_by", "reason")} for r in requests],
                     hide_index=True, width="stretch", height=318)
    cr_id = st.selectbox("심사할 요청", pending_ids or ["(pending 없음)"])
    if st.button("심사 시작 (SSE 스트림)", type="primary", disabled=not pending_ids):
        code, created = call("POST", "/api/reviews", user_id, json={"cr_id": cr_id})
        if code != 201:
            st.session_state["frames"] = [{"type": "error", "status": code, **created.get("detail", {})}]
        else:
            st.session_state["thread_id"] = created["thread_id"]
            st.session_state["frames"] = stream_review(created["thread_id"], user_id)
        st.rerun()

    thread_id = st.session_state.get("thread_id")
    if st.session_state.get("frames"):
        st.markdown(f"**서버가 보낸 프레임** · 스레드 `{thread_id or '-'}`")
        lines, answer, used = [], "", None
        for f in st.session_state["frames"]:
            if f["type"] == "token":
                answer += f["text"]
            elif f["type"] == "tool_call":
                lines.append(f"tool_call    {f['tool']} {json.dumps(f['args'], ensure_ascii=False)}")
            elif f["type"] == "tool_result":
                r = f["result"]
                brief = r.get("verdict") or ("applied" if r.get("applied") else "rejected" if r.get("rejected") else r.get("reason", "") or r.get("text", ""))
                lines.append(f"tool_result  {f['tool']} → {brief} {json.dumps(r.get('reasons', []), ensure_ascii=False) if 'reasons' in r else ''}")
            elif f["type"] == "interrupt":
                lines.append(f"interrupt    {f['pending']['action']} 앞에서 멈춤")
            elif f["type"] == "done":
                lines.append(f"done         status={f['status']}")
                used = f.get("usage")
            elif f["type"] == "error":
                lines.append(f"{'HTTP ' + str(f['status']) if 'status' in f else 'error':<12} {f.get('code', '')} · {f.get('message', '')}")
            else:
                lines.append(f"{f['type']:<12} {f.get('detail', '')}")
        st.code("\n".join(lines), language=None)
        tokens = sum(1 for f in st.session_state["frames"] if f["type"] == "token")
        if answer:
            st.info(answer.strip())
            st.caption(f"위 답은 모델이 보낸 token 프레임 {tokens}개를 이어 붙인 것입니다.")
        if used:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("모델 호출", f"{used['model_calls']}회")
            m2.metric("입력 토큰", f"{used['input_tokens']:,}")
            m3.metric("출력 토큰", f"{used['output_tokens']:,}")
            m4.metric("응답 대기", f"{used['latency_ms'] / 1000:.1f}초")
            st.caption(f"이 심사 요청 하나의 실제 사용량 · 모델 `{used['model']}`")

with right:
    st.subheader("승인 대기함")
    code, inbox = call("GET", "/api/inbox", user_id)
    if code == 403:
        st.warning("승인 대기함은 편성 책임자만 볼 수 있습니다(HTTP 403 · NOT_APPROVER). 왼쪽에서 사용자를 바꿔 보세요.")
        inbox = []
    elif code != 200:
        show_error(code, inbox)
        inbox = []
    elif not inbox:
        st.caption("대기 중인 승인이 없습니다.")
    for item in inbox:
        with st.container(border=True):
            st.markdown(f"**{item['cr_id']} · {item['program']}** — {item['reason']}")
            moves = " / ".join(f"{sid} → {span[0][5:].replace('T', ' ')}" for sid, span in item["moves"].items())
            st.caption(f"승인 사유 {', '.join(item['reasons'])} · 옮길 자리 {moves} · 스레드 `{item['thread_id']}`")
            reason = st.text_input("반려 사유", key=f"reason-{item['thread_id']}", placeholder="반려할 때만 적습니다")
            a, b = st.columns(2)
            if a.button("✅ 승인", key=f"ok-{item['thread_id']}", type="primary"):
                st.session_state["decision"] = call("POST", f"/api/reviews/{item['thread_id']}/resume", user_id, json={"type": "approve"})
                st.rerun()
            if b.button("❌ 반려", key=f"no-{item['thread_id']}"):
                st.session_state["decision"] = call("POST", f"/api/reviews/{item['thread_id']}/resume", user_id,
                                                    json={"type": "reject", "message": reason or "사유 없음"})
                st.rerun()
    decision = st.session_state.get("decision")
    if decision:
        if decision[0] == 200:
            st.success(decision[1]["answer"])
            du = decision[1].get("usage") or {}
            st.caption(f"이 결정에 쓴 실제 사용량 · 모델 호출 {du.get('model_calls', 0)}회 · 입력 {du.get('input_tokens', 0):,} / 출력 {du.get('output_tokens', 0):,} 토큰 · "
                       f"응답 대기 {du.get('latency_ms', 0) / 1000:.1f}초")
        else:
            show_error(*decision)

    if thread_id:
        with st.expander("이 화면에서 시작한 심사 스레드 — 직접 요청해 보기", expanded=False):
            st.caption("같은 스레드를 다른 사용자로 조회하거나, 이미 끝난 승인을 한 번 더 보내 보세요.")
            c1, c2 = st.columns(2)
            if c1.button("상태 조회 (GET)"):
                st.session_state["probe"] = call("GET", f"/api/reviews/{thread_id}", user_id)
            if c2.button("승인 다시 보내기 (POST /resume)"):
                st.session_state["probe"] = call("POST", f"/api/reviews/{thread_id}/resume", user_id, json={"type": "approve"})
            probe = st.session_state.get("probe")
            if probe:
                st.code(f"HTTP {probe[0]}\n{json.dumps(probe[1], ensure_ascii=False, indent=1)}", language="json")

    st.subheader("편성표")
    day = st.selectbox("날짜", ["2027-04-09", "2027-04-10", "2027-04-11", "2027-04-08"])
    code, slots = call("GET", "/api/schedule", user_id, params={"date": day})
    if code == 200:
        st.dataframe(slots, hide_index=True, width="stretch")
        st.caption("승인 대기 중에는 편성표가 바뀌지 않습니다. 승인하면 시간이 바뀌고, 반려하면 그대로입니다.")
    else:
        show_error(code, slots)
