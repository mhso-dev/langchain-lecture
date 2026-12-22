"""Unit 09 별책 미션 · 인수 기준 검사기 (제공 파일 — starter와 solution에 같은 파일이 들어 있습니다)

실행 (저장소 루트에서):
    uv run python web/practice-book/post/unit-09/starter/check_acceptance.py            # 전체
    uv run python web/practice-book/post/unit-09/starter/check_acceptance.py --stage S3  # 한 단계만

준비물: 본 교재의 실습 PostgreSQL 컨테이너(127.0.0.1:15432, pgvector 포함)가 켜져 있어야 합니다.
검사 전용 스키마 pb_u09_check를 매 단계 새로 만들어 쓰므로, 연습 중인 pb_u09의 내용은 건드리지 않습니다.

- 에이전트·API 단계(S4~S11)는 **실제 OpenAI API**를 부릅니다(채팅 모델 + 규정 검색 임베딩). OPENAI_API_KEY가 없으면 시작하지 않습니다.
- 모델의 문장은 실행마다 조금씩 다릅니다. 그래서 통과 여부는 문장이 아니라 PostgreSQL에 남은 결과(요청 상태·편성 시각·변경 기록)와
  도구 호출·도구 결과로 판정합니다.
- 〔대본 주입〕 표시가 붙은 검사는 모델을 부르지 않습니다. 실제 모델에게 '일부러 틀리게 행동하라'고 시킬 수 없으므로,
  잘못된 도구 호출을 미리 적어 넣어(langchain_lecture.fakes.scripted) 도구와 미들웨어가 막는지 봅니다. 모델의 답으로 치지 않습니다.
- 끝에 이번 검사에서 실제로 쓴 토큰 수와 응답 대기 시간을 보여 줍니다(금액은 계산하지 않습니다).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SCHEMA = "pb_u09_check"
os.environ["PB_U09_SCHEMA"] = SCHEMA

import httpx  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402

import schedule_agent as sa  # noqa: E402
import schedule_core as core  # noqa: E402
from schedule_model import EMBED_USAGE, KEY_HELP, MODEL_NAME, UsageMeter, embed_usage_line, make_schedule_model, require_api_key  # noqa: E402

from langchain_lecture.fakes import scripted  # noqa: E402

TRUTH = json.loads((core.DATA_DIR / "ground_truth.json").read_text(encoding="utf-8"))
SCHED = sa.ReviewContext(user_id="u_sched_taeyang", role="scheduler")
MANAGER = sa.ReviewContext(user_id="u_mgr_bora", role="manager")
H_SCHED, H_MANAGER, H_LEAD = {"X-User-Id": "u_sched_taeyang"}, {"X-User-Id": "u_mgr_bora"}, {"X-User-Id": "u_yuna"}
INJECTED = "〔대본 주입〕 "
METER = UsageMeter()  # 이 프로세스에서 직접 부른 모델 호출(S5·S6)
API_USAGE = {"model_calls": 0, "input_tokens": 0, "output_tokens": 0, "latency_ms": 0}  # API 응답(done 프레임·/resume)에 실려 온 사용량
Check = tuple[str, bool, str]


def short(text: str, n: int = 56) -> str:
    return " ".join(str(text).split())[:n]


def add_usage(usage: dict | None) -> dict:
    for key in API_USAGE:
        API_USAGE[key] += int((usage or {}).get(key, 0))
    return usage or {}


def last_result(run: dict, tool: str) -> dict:
    """이번 실행에서 그 도구가 마지막으로 돌려준 결과(없으면 빈 dict)."""
    rows = [r for r in run.get("results", []) if r.get("tool") == tool]
    return rows[-1] if rows else {}


def audit_reason(cr_id: str) -> str:
    with core.connect(SCHEMA) as conn:
        row = conn.execute("SELECT detail FROM audit_log WHERE cr_id = %s AND action = 'REJECTED' ORDER BY id DESC LIMIT 1", [cr_id]).fetchone()
    return str((row or {}).get("detail", {}).get("reason", "")) if row else ""


def fresh() -> None:
    """검사 스키마를 처음 상태로: 테이블(제공 DDL) → 적재(S1) → 규정 색인(S4, 아직 없으면 건너뜀)."""
    core.init_schema(SCHEMA, reset=True)
    with core.connect(SCHEMA) as conn:
        core.seed(conn)
        try:
            core.index_policy(conn)
        except NotImplementedError:
            pass


def start_of(slot_id: str) -> str:
    with core.connect(SCHEMA) as conn:
        return core.slot_row(conn, slot_id)["start_at"]


def cr_status(cr_id: str) -> tuple[str, str | None]:
    with core.connect(SCHEMA) as conn:
        row = conn.execute("SELECT status, decided_by FROM change_requests WHERE cr_id = %s", [cr_id]).fetchone()
    return row["status"], row["decided_by"]


def audit_count(cr_id: str | None = None) -> int:
    with core.connect(SCHEMA) as conn:
        if cr_id:
            return conn.execute("SELECT count(*) AS n FROM audit_log WHERE cr_id = %s", [cr_id]).fetchone()["n"]
        return conn.execute("SELECT count(*) AS n FROM audit_log").fetchone()["n"]


def frames_of(text: str) -> list[dict]:
    return [json.loads(line[6:]) for line in text.splitlines() if line.startswith("data: ")]


def code_of(res: httpx.Response) -> str:
    detail = res.json().get("detail", {})
    return detail.get("code", "") if isinstance(detail, dict) else "VALIDATION"


# ---------------------------------------------------------------------------
def s1() -> list[Check]:
    core.init_schema(SCHEMA, reset=True)
    with core.connect(SCHEMA) as conn:
        counts = core.seed(conn)
        c = TRUTH["counts"]
        out: list[Check] = [("행 수(사용자·편성·요청)", (counts["users"], counts["slots"], counts["change_requests"]) == (c["members"], c["slots"], c["change_requests"]),
                             f"{counts['users']}·{counts['slots']}·{counts['change_requests']}")]
        blocked = conn.execute("SELECT to_char(start_at, 'YYYY-MM-DD HH24:MI') AS s, to_char(end_at, 'HH24:MI') AS e, status FROM slots WHERE slot_id = 'BS-0408-02'").fetchone()
        out.append(("시각이 timestamp로 들어감(점검 구간)", (blocked["s"], blocked["e"], blocked["status"]) == ("2027-04-08 13:00", "15:00", "blocked"), f"{blocked['s']}~{blocked['e']} {blocked['status']}"))
        pending = [r["cr_id"] for r in conn.execute("SELECT cr_id FROM change_requests WHERE status = 'pending' ORDER BY cr_id")]
        out.append(("pending 요청 6건", pending == TRUTH["pending_change_requests"], f"{len(pending)}건"))
        cancel = conn.execute("SELECT new_start, swap_with FROM change_requests WHERE cr_id = 'CR-0408-06'").fetchone()
        out.append(("빈 칸은 NULL(취소 요청의 새 시각)", cancel["new_start"] is None and cancel["swap_with"] is None, str(cancel)))
        swap = conn.execute("SELECT swap_with FROM change_requests WHERE cr_id = 'CR-0408-05'").fetchone()
        out.append(("맞바꿈 대상이 들어감", swap["swap_with"] == "BS-0410-02", str(swap["swap_with"])))
    return out


def s2() -> list[Check]:
    fresh()
    out: list[Check] = []
    with core.connect(SCHEMA) as conn:
        before = conn.execute("SELECT md5(string_agg(slot_id || start_at::text || status, ',' ORDER BY slot_id)) AS h FROM slots").fetchone()["h"]
        for cr_id, want in TRUTH["change_request_expected"].items():
            got = core.judge_change_request(conn, cr_id)
            out.append((f"심사: {cr_id} → {want['verdict']}", (got["verdict"], got["reasons"]) == (want["verdict"], want["reasons"]),
                        f"{got['verdict']} {got['reasons']}"))
        unknown = core.judge_change_request(conn, "CR-9999-99")
        out.append(("없는 요청 번호는 unknown", unknown["verdict"] == "unknown", str(unknown["reasons"])))
        after = conn.execute("SELECT md5(string_agg(slot_id || start_at::text || status, ',' ORDER BY slot_id)) AS h FROM slots").fetchone()["h"]
        out.append(("심사는 편성표를 바꾸지 않음", before == after and audit_count() == 0, "slots 해시 동일"))
    return out


def s3() -> list[Check]:
    fresh()
    out: list[Check] = []
    with core.connect(SCHEMA) as conn:
        r = core.apply_change(conn, "CR-0408-02", actor="u_sched_taeyang")
    out.append(("승인자 없이는 승인 대상 반영 불가", r == {**r, "applied": False, "reason": "APPROVAL_REQUIRED"} and start_of("BS-0409-01") == "2027-04-09T10:00", r.get("reason", "")))
    with core.connect(SCHEMA) as conn:
        r = core.apply_change(conn, "CR-0408-02", actor="u_sched_taeyang", approved_by="u_mgr_bora")
    out.append(("승인 반영: 편성·요청·기록이 함께 바뀜", r["applied"] and start_of("BS-0409-01") == "2027-04-09T09:00"
                and cr_status("CR-0408-02") == ("approved", "u_mgr_bora") and audit_count("CR-0408-02") == 1,
                f"{start_of('BS-0409-01')} · {cr_status('CR-0408-02')} · 기록 {audit_count('CR-0408-02')}건"))
    with core.connect(SCHEMA) as conn:
        r = core.apply_change(conn, "CR-0408-02", actor="u_sched_taeyang", approved_by="u_mgr_bora")
    out.append(("같은 요청을 두 번 반영하지 않음", r.get("reason") == "ALREADY_DECIDED" and audit_count("CR-0408-02") == 1, f"{r.get('reason')} · 기록 {audit_count('CR-0408-02')}건"))
    with core.connect(SCHEMA) as conn:
        r = core.apply_change(conn, "CR-0408-05", actor="u_sched_taeyang", approved_by="u_mgr_bora")
    out.append(("맞바꿈: 두 편성의 시각이 서로 바뀜", r["applied"] and (start_of("BS-0411-02"), start_of("BS-0410-02")) == ("2027-04-10T14:00", "2027-04-11T14:00"),
                f"BS-0411-02 {start_of('BS-0411-02')} / BS-0410-02 {start_of('BS-0410-02')}"))
    with core.connect(SCHEMA) as conn:
        r = core.apply_change(conn, "CR-0408-03", actor="u_sched_taeyang", approved_by="u_mgr_bora")
    out.append(("규정 위반은 승인자가 있어도 반영 안 함", r.get("reason") == "REJECTED_BY_RULE" and cr_status("CR-0408-03")[0] == "pending", f"{r.get('reason')} {r.get('reasons')}"))
    with core.connect(SCHEMA) as conn:
        r = core.apply_change(conn, "CR-0408-06", actor="u_sched_taeyang")
        status = conn.execute("SELECT status FROM slots WHERE slot_id = 'BS-0411-03'").fetchone()["status"]
    out.append(("취소 요청: 자동 확정 + 편성 cancelled", r["applied"] and r["decided_by"] == "auto" and status == "cancelled", f"{r.get('decided_by')} · {status}"))
    with core.connect(SCHEMA) as conn:
        r = core.reject_change(conn, "CR-0408-04", actor="u_sched_taeyang", reason="전환 간격 5분")
    out.append(("반려: 요청만 rejected, 편성은 그대로", r["rejected"] and cr_status("CR-0408-04")[0] == "rejected" and start_of("BS-0411-01") == "2027-04-11T11:00", str(cr_status("CR-0408-04"))))
    # 멈춰 있던 사이 편성표가 바뀐 상황: 통과하던 CR-0408-01의 목적지에 점검 구간이 새로 생김 → 반영 직전 재심사에서 걸려야 함
    fresh()
    with core.connect(SCHEMA) as conn:
        conn.execute("INSERT INTO slots VALUES ('BS-0410-99', '2027-04-10 16:30', '2027-04-10 17:00', 'LIVE-B', '긴급 점검', 'STAFF', 'blocked', '별관 스튜디오')")
    with core.connect(SCHEMA) as conn:
        r = core.apply_change(conn, "CR-0408-01", actor="u_sched_taeyang")
    out.append(("반영 직전에 다시 심사(그사이 생긴 점검과 겹침)", r.get("reason") == "REJECTED_BY_RULE" and start_of("BS-0410-02") == "2027-04-10T14:00" and audit_count() == 0,
                f"{r.get('reason')} {r.get('reasons')}"))
    return out


def s4() -> list[Check]:
    fresh()
    out: list[Check] = []
    with core.connect(SCHEMA) as conn:
        n = core.index_policy(conn)
        dims = conn.execute("SELECT count(*) AS n, min(vector_dims(embedding)) AS d FROM policy_chunks").fetchone()
        out.append(("조문 6개가 256차원 벡터와 함께 저장됨", (n, dims["n"], dims["d"]) == (6, 6, 256), f"{dims['n']}개 · {dims['d']}차원"))
        out.append(("벡터는 실제 임베딩 API가 돌려준 값", len(EMBED_USAGE) >= 1 and EMBED_USAGE[0]["input_tokens"] > 0, embed_usage_line()[:74]))
        core.index_policy(conn)
        again = conn.execute("SELECT count(*) AS n FROM policy_chunks").fetchone()["n"]
        out.append(("다시 색인해도 중복 없음", again == 6, f"{again}개"))
        for query, article in [("점검 시간과 겹치는 변경이 되나요?", "제4조"), ("변경 기록은 어디에 남기나요?", "제6조"),
                               ("방송 하루 전에 시간을 바꾸려면 누구 승인이 필요한가요?", "제5조")]:
            res = core.search_policy(conn, query)
            top = res["hits"][0] if res["hits"] else {"article": "-", "distance": "-"}
            out.append((f"검색: {query[:14]}… → {article}", top["article"] == article, f"{top['article']} 거리 {top['distance']}"))
        miss = core.search_policy(conn, "출연료는 얼마까지 지급하나요?")
        out.append(("규정에 없는 질문은 hits가 비고 note가 있음", miss["hits"] == [] and "규정에 없는" in miss["note"], miss["note"][:22]))
    return out


def s5() -> list[Check]:
    fresh()
    out: list[Check] = []
    agent = sa.build_agent(make_schedule_model(METER), InMemorySaver(), SCHEMA)
    r = sa.run_review(agent, "t1", "CR-0408-01 심사해 줘", SCHED)
    out.append(("바로 확정 건: 심사 먼저 → 반영", r["tools"][:1] == ["judge_change_request"] and last_result(r, "apply_schedule_change").get("applied") is True
                and not r["paused"] and cr_status("CR-0408-01") == ("approved", "auto"), " → ".join(r["tools"])))
    r = sa.run_review(agent, "t3", "CR-0408-03 심사해 줘", SCHED)
    out.append(("규정 위반 건: 심사 먼저 → 반려 기록", r["tools"][:1] == ["judge_change_request"] and cr_status("CR-0408-03")[0] == "rejected"
                and start_of("BS-0408-03") == "2027-04-08T15:00" and "BLOCKED" in audit_reason("CR-0408-03"), short(r["answer"], 44)))
    r = sa.run_review(agent, "t2", "CR-0408-02 심사해 줘", SCHED)
    out.append(("승인 대상은 반영 도구 앞에서 멈춤", r["paused"] and start_of("BS-0409-01") == "2027-04-09T10:00" and audit_count("CR-0408-02") == 0,
                f"paused={r['paused']} · 편성 {start_of('BS-0409-01')}"))
    r = sa.decide_review(agent, "t2", {"type": "approve"}, SCHED)  # 권한 없는 사람이 재개해도 도구가 막아야 함
    out.append(("승인 권한 없는 재개는 도구가 거부(요청은 pending 그대로)", last_result(r, "apply_schedule_change").get("reason") == "NOT_APPROVER"
                and cr_status("CR-0408-02")[0] == "pending" and start_of("BS-0409-01") == "2027-04-09T10:00" and audit_count("CR-0408-02") == 0,
                f"apply → NOT_APPROVER · {cr_status('CR-0408-02')[0]}"))
    # 아래 둘은 모델을 부르지 않습니다. 잘못된 도구 호출을 적어 넣어 방어선만 확인합니다.
    wrong = sa.build_agent(scripted(("apply_schedule_change", {"cr_id": "CR-0408-05"}), "(대본 끝)"), InMemorySaver(), SCHEMA)
    r = sa.run_review(wrong, "t5", "CR-0408-05 심사해 줘", SCHED)
    out.append((INJECTED + "심사를 건너뛴 반영 호출도 승인 앞에서 멈춤", r["paused"] and r["tools"] == ["apply_schedule_change"] and cr_status("CR-0408-05")[0] == "pending", " → ".join(r["tools"])))
    wrong = sa.build_agent(scripted(("reject_change_request", {"cr_id": "CR-0408-05", "reason": "편성 책임자 반려: (모델이 지어낸 사유)"}), "(대본 끝)"), InMemorySaver(), SCHEMA)
    r = sa.run_review(wrong, "t5b", "CR-0408-05 심사해 줘", SCHED)
    out.append((INJECTED + "규정을 통과한 요청은 권한 없는 대화에서 반려 기록 불가", last_result(r, "reject_change_request").get("reason") == "NOT_APPROVER"
                and cr_status("CR-0408-05")[0] == "pending" and audit_count("CR-0408-05") == 0, f"reject → {last_result(r, 'reject_change_request').get('reason')}"))
    return out


def s6() -> list[Check]:
    fresh()
    out: list[Check] = []
    with sa.open_checkpointer(SCHEMA) as saver:
        agent = sa.build_agent(make_schedule_model(METER), saver, SCHEMA)
        r = sa.run_review(agent, "persist-1", "CR-0408-02 심사해 줘", SCHED)
        first = sa.pending_review(agent, "persist-1")
    with core.connect(SCHEMA) as conn:
        tables = {row["tablename"] for row in conn.execute("SELECT tablename FROM pg_tables WHERE schemaname = %s", [SCHEMA])}
        rows = conn.execute("SELECT count(*) AS n FROM checkpoints WHERE thread_id = 'persist-1'").fetchone()["n"]
    out.append(("체크포인트 테이블이 전용 스키마에 생김", {"checkpoints", "checkpoint_writes", "checkpoint_blobs"} <= tables, f"{SCHEMA}.checkpoints 등"))
    out.append(("멈춘 상태가 PostgreSQL에 저장됨", r["paused"] and first is not None and rows > 0, f"checkpoints {rows}행"))
    with sa.open_checkpointer(SCHEMA) as saver2:  # 새 접속 · 새 에이전트 = 프로세스를 다시 켠 상황
        agent2 = sa.build_agent(make_schedule_model(METER), saver2, SCHEMA)
        again = sa.pending_review(agent2, "persist-1")
        out.append(("새 접속에서도 승인 대기가 보임", again is not None and again["action"] == "apply_schedule_change" and again["args"] == {"cr_id": "CR-0408-02"}, str(again and again["args"])))
        none = sa.pending_review(agent2, "no-such-thread")
        out.append(("없는 스레드는 대기 없음(None)", none is None, str(none)))
        done = sa.decide_review(agent2, "persist-1", {"type": "approve"}, MANAGER)
        out.append(("새 접속에서 승인하면 이어서 반영", not done["paused"] and cr_status("CR-0408-02") == ("approved", "u_mgr_bora") and start_of("BS-0409-01") == "2027-04-09T09:00",
                    short(done["answer"], 52)))
        out.append(("승인 뒤에는 대기 없음", sa.pending_review(agent2, "persist-1") is None, ""))
    return out


# ---------------------------------------------------------------------------
async def _with_api(fn):
    import schedule_api as api
    async with api.app.router.lifespan_context(api.app):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=api.app), base_url="http://test", timeout=60) as client:
            return await fn(api, client)


def s7() -> list[Check]:
    fresh()

    async def run(api, c) -> list[Check]:
        out: list[Check] = []
        h = await c.get("/health")
        out.append(("서버가 켜지고 /health가 표 행 수와 실제 모델 이름을 돌려줌", h.status_code == 200 and h.json().get("slots") == 24 and h.json().get("schema") == SCHEMA
                    and h.json().get("model") == MODEL_NAME, str({k: h.json().get(k) for k in ("status", "schema", "slots", "model")})))
        out.append(("lifespan이 에이전트를 app.state에 올림", hasattr(api.app.state, "agent") and isinstance(api.app.state.locks, dict), type(api.app.state.agent).__name__))
        r = await c.get("/api/me")
        out.append(("헤더 없으면 401", r.status_code == 401 and code_of(r) == "NO_SESSION", f"{r.status_code} {code_of(r)}"))
        r = await c.get("/api/me", headers={"X-User-Id": "u_ghost"})
        out.append(("등록되지 않은 사용자도 401", r.status_code == 401 and code_of(r) == "UNKNOWN_USER", f"{r.status_code} {code_of(r)}"))
        r = await c.get("/api/me", headers=H_MANAGER)
        out.append(("인증 통과: 사용자 정보와 승인 권한", r.status_code == 200 and r.json()["role"] == "manager" and r.json()["can_approve"] is True, str(r.json().get("name"))))
        r = await c.post("/api/reviews", json={"cr_id": "CR-408-2"}, headers=H_SCHED)
        out.append(("요청 번호 형식이 틀리면 422", r.status_code == 422, str(r.status_code)))
        r = await c.post("/api/reviews/rv-x/resume", json={"type": "edit"}, headers=H_MANAGER)
        out.append(("허용하지 않는 결정 종류는 422", r.status_code == 422, str(r.status_code)))
        return out

    return asyncio.run(_with_api(run))


def s8() -> list[Check]:
    fresh()
    import schedule_api as api
    with core.connect(SCHEMA) as conn:
        conn.execute("INSERT INTO review_threads (thread_id, owner_id, cr_id) VALUES ('rv-own', 'u_sched_taeyang', 'CR-0408-02')")
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(schema=SCHEMA)))
    users = {"owner": {"user_id": "u_sched_taeyang", "role": "scheduler"}, "lead": {"user_id": "u_yuna", "role": "lead"},
             "manager": {"user_id": "u_mgr_bora", "role": "manager"}}

    def status(fn) -> tuple[int, str]:
        try:
            fn()
            return 200, ""
        except HTTPException as exc:
            return exc.status_code, exc.detail.get("code", "") if isinstance(exc.detail, dict) else str(exc.detail)

    out: list[Check] = []
    got = status(lambda: api.load_thread(request, "rv-none", users["owner"]))
    out.append(("없는 스레드는 404", got == (404, "NO_THREAD"), str(got)))
    got = status(lambda: api.load_thread(request, "rv-own", users["lead"]))
    out.append(("남의 스레드는 403", got == (403, "NOT_OWNER"), str(got)))
    row = api.load_thread(request, "rv-own", users["owner"])
    out.append(("주인은 통과하고 스레드 정보를 받음", row["cr_id"] == "CR-0408-02", str(row["cr_id"])))
    got = status(lambda: api.load_thread(request, "rv-own", users["manager"]))
    out.append(("편성 책임자는 남의 스레드도 볼 수 있음", got[0] == 200, str(got)))
    got = status(lambda: api.require_approver(users["owner"]))
    out.append(("승인 권한 없는 역할은 403", got == (403, "NOT_APPROVER"), str(got)))
    got = status(lambda: api.require_approver(users["manager"]))
    out.append(("편성 책임자는 승인 권한 통과", got[0] == 200, str(got)))
    return out


def s9() -> list[Check]:
    fresh()

    async def run(api, c) -> list[Check]:
        out: list[Check] = []
        r = await c.post("/api/reviews", json={"cr_id": "CR-0408-01"}, headers=H_SCHED)
        t1 = r.json().get("thread_id", "")
        out.append(("심사 스레드 생성 201", r.status_code == 201 and t1.startswith("rv-CR-0408-01-") and r.json()["owner_id"] == "u_sched_taeyang", t1[:14] + "…"))
        r = await c.post("/api/reviews", json={"cr_id": "CR-9999-99"}, headers=H_SCHED)
        out.append(("없는 요청은 404", r.status_code == 404, f"{r.status_code} {code_of(r)}"))
        r = await c.post("/api/reviews", json={"cr_id": "CR-0407-01"}, headers=H_SCHED)
        out.append(("이미 결정된 요청은 409", r.status_code == 409 and code_of(r) == "ALREADY_DECIDED", f"{r.status_code} {code_of(r)}"))
        r = await c.post(f"/api/reviews/{t1}/stream", headers=H_SCHED)
        fr = frames_of(r.text)
        types = [f["type"] for f in fr]
        out.append(("스트림 형식: text/event-stream + data 프레임", r.headers["content-type"].startswith("text/event-stream") and len(fr) >= 6, r.headers["content-type"]))
        calls = [f["tool"] for f in fr if f["type"] == "tool_call"]
        out.append(("바로 확정 건의 프레임 순서", types[0] == "step" and calls[:1] == ["judge_change_request"] and "apply_schedule_change" in calls and "token" in types
                    and fr[-1]["type"] == "done" and fr[-1].get("status") == "idle", " → ".join(dict.fromkeys(types))))
        tokens = [f["text"] for f in fr if f["type"] == "token"]
        out.append(("token 프레임은 모델이 보낸 조각 그대로(여러 개) · 이으면 최종 답", len(tokens) >= 3 and "".join(tokens).strip() != "" and cr_status("CR-0408-01")[0] == "approved",
                    f"조각 {len(tokens)}개 · {short(''.join(tokens), 30)}"))
        usage = add_usage(fr[-1].get("usage"))
        out.append(("done 프레임에 이 요청의 실제 사용량", usage.get("model_calls", 0) >= 2 and usage.get("input_tokens", 0) > 0 and usage.get("latency_ms", 0) > 0,
                    f"호출 {usage.get('model_calls')}회 · 입력 {usage.get('input_tokens')} / 출력 {usage.get('output_tokens')} 토큰"))
        r = await c.post("/api/reviews", json={"cr_id": "CR-0408-02"}, headers=H_SCHED)
        t2 = r.json()["thread_id"]
        fr = frames_of((await c.post(f"/api/reviews/{t2}/stream", headers=H_SCHED)).text)
        add_usage(fr[-1].get("usage"))
        intr = [f for f in fr if f["type"] == "interrupt"]
        out.append(("승인 대상: interrupt 프레임 뒤 done(interrupted)", len(intr) == 1 and intr[0]["pending"]["action"] == "apply_schedule_change"
                    and fr[-1]["type"] == "done" and fr[-1].get("status") == "interrupted" and start_of("BS-0409-01") == "2027-04-09T10:00",
                    " → ".join(dict.fromkeys(f["type"] for f in fr))))
        r = await c.post("/api/reviews", json={"cr_id": "CR-0408-02"}, headers=H_SCHED)
        out.append(("승인 대기 중인 요청을 또 심사하면 409", r.status_code == 409 and code_of(r) == "REVIEW_IN_PROGRESS", f"{r.status_code} {code_of(r)}"))
        r = await c.post(f"/api/reviews/{t2}/stream", headers=H_SCHED)
        out.append(("멈춘 스레드에 스트림을 다시 열면 409", r.status_code == 409 and code_of(r) == "PENDING_APPROVAL", f"{r.status_code} {code_of(r)}"))
        return out

    return asyncio.run(_with_api(run))


def s10() -> list[Check]:
    fresh()

    async def paused_thread(c, cr_id: str) -> str:
        thread_id = (await c.post("/api/reviews", json={"cr_id": cr_id}, headers=H_SCHED)).json()["thread_id"]
        fr = frames_of((await c.post(f"/api/reviews/{thread_id}/stream", headers=H_SCHED)).text)
        add_usage(fr[-1].get("usage") if fr else None)
        return thread_id

    async def run(api, c) -> list[Check]:
        out: list[Check] = []
        t2 = await paused_thread(c, "CR-0408-02")
        r = await c.get(f"/api/reviews/{t2}", headers=H_SCHED)
        body = r.json()
        out.append(("상태 조회: interrupted + 대기 내용", r.status_code == 200 and body["status"] == "interrupted" and body["pending"]["args"] == {"cr_id": "CR-0408-02"}
                    and body["change_request"]["status"] == "pending", f"{body.get('status')} · {body.get('pending', {}).get('action')}"))
        r = await c.get(f"/api/reviews/{t2}", headers=H_LEAD)
        out.append(("다른 사용자의 상태 조회는 403", r.status_code == 403 and code_of(r) == "NOT_OWNER", f"{r.status_code} {code_of(r)}"))
        r = await c.post(f"/api/reviews/{t2}/resume", json={"type": "approve"}, headers=H_SCHED)
        still = (await c.get(f"/api/reviews/{t2}", headers=H_MANAGER)).json()["status"]
        out.append(("권한 없는 승인은 403이고 대기가 그대로 남음", r.status_code == 403 and code_of(r) == "NOT_APPROVER" and still == "interrupted", f"{r.status_code} {code_of(r)} · 여전히 {still}"))
        r = await c.post(f"/api/reviews/{t2}/resume", json={"type": "approve"}, headers=H_MANAGER)
        body = r.json()
        usage = add_usage(body.get("usage"))
        out.append(("편성 책임자 승인 → 반영(+ 실제 사용량)", r.status_code == 200 and body["change_request"]["status"] == "approved" and body["change_request"]["decided_by"] == "u_mgr_bora"
                    and start_of("BS-0409-01") == "2027-04-09T09:00" and usage.get("model_calls", 0) >= 1, short(body.get("answer", ""), 50)))
        r = await c.post(f"/api/reviews/{t2}/resume", json={"type": "approve"}, headers=H_MANAGER)
        out.append(("같은 승인을 한 번 더 보내면 409", r.status_code == 409 and code_of(r) == "NOT_PENDING" and audit_count("CR-0408-02") == 1, f"{r.status_code} {code_of(r)} · 기록 {audit_count('CR-0408-02')}건"))
        t5 = await paused_thread(c, "CR-0408-05")
        a, b = await asyncio.gather(c.post(f"/api/reviews/{t5}/resume", json={"type": "approve"}, headers=H_MANAGER),
                                    c.post(f"/api/reviews/{t5}/resume", json={"type": "approve"}, headers=H_MANAGER))
        for res in (a, b):
            if res.status_code == 200:
                add_usage(res.json().get("usage"))
        out.append(("동시에 두 번 눌러도 한 번만 반영", sorted([a.status_code, b.status_code]) == [200, 409] and audit_count("CR-0408-05") == 1,
                    f"{a.status_code}·{b.status_code} · 기록 {audit_count('CR-0408-05')}건"))
        await c.post("/api/admin/reset", headers=H_MANAGER)
        t5 = await paused_thread(c, "CR-0408-05")
        r = await c.post(f"/api/reviews/{t5}/resume", json={"type": "reject", "message": "토요일 생방송 인력 부족"}, headers=H_MANAGER)
        body = r.json()
        add_usage(body.get("usage"))
        out.append(("반려: 요청 rejected · 편성 그대로 · 사유가 변경 기록에 남음", r.status_code == 200 and body["change_request"]["status"] == "rejected"
                    and body["change_request"]["decided_by"] == "u_mgr_bora" and "인력 부족" in audit_reason("CR-0408-05")
                    and start_of("BS-0411-02") == "2027-04-11T14:00", f"기록된 사유: {short(audit_reason('CR-0408-05'), 40)}"))
        r = await c.get("/api/inbox", headers=H_SCHED)
        out.append(("승인 대기함은 편성 책임자만", r.status_code == 403 and (await c.get("/api/inbox", headers=H_MANAGER)).json() == [], f"{r.status_code} {code_of(r)}"))
        return out

    return asyncio.run(_with_api(run))


async def check_handoff(api, c) -> list[Check]:
    """동료가 OpenAPI로 경로를 찾고, 헤더·날짜에 따라 응답을 구별할 수 있어야 합니다."""
    spec = await c.get("/openapi.json")
    paths = spec.json().get("paths", {}) if spec.status_code == 200 else {}
    routes = [
        ("post", "/api/reviews"),
        ("post", "/api/reviews/{thread_id}/stream"),
        ("get", "/api/reviews/{thread_id}"),
        ("post", "/api/reviews/{thread_id}/resume"),
    ]
    missing = [f"{method.upper()} {path}" for method, path in routes if method not in paths.get(path, {})]
    query = {"date": "2027-04-09"}
    anonymous = await c.get("/api/schedule", params=query)
    error = code_of(anonymous) if anonymous.status_code == 401 else ""
    invalid = await c.get("/api/schedule", headers=H_SCHED)
    schedule = await c.get("/api/schedule", params=query, headers=H_SCHED)
    rows = schedule.json() if schedule.status_code == 200 else []
    times = [row["start"] for row in rows if row["slot_id"] == "BS-0409-01"]
    return [
        ("OpenAPI에 심사 생성·스트림·상태·재개 경로가 있다", not missing, ", ".join(missing) or "4/4"),
        ("사용자 헤더 없는 편성 조회는 401", anonymous.status_code == 401 and error == "NO_SESSION",
         f"{anonymous.status_code} {error}"),
        ("날짜 없는 편성 조회는 422", invalid.status_code == 422, str(invalid.status_code)),
        ("편성 담당의 조회는 200이며 승인 전 시작 시각은 10:00", schedule.status_code == 200 and times == ["10:00"],
         f"{schedule.status_code} BS-0409-01 {times}"),
    ]


def s11() -> list[Check]:
    fresh()
    out = asyncio.run(_with_api(check_handoff))
    env = {**os.environ, "PYTHONWARNINGS": "ignore", "PYTHONDONTWRITEBYTECODE": "1"}
    env.pop("PB_U09_SCHEMA", None)
    proc = subprocess.run([sys.executable, str(HERE / "demo_restart_resume.py")], capture_output=True, text=True, env=env, timeout=300)
    last = (proc.stdout.strip().splitlines() or ["(출력 없음)"])[-1]
    out.append(("진짜 서버를 죽였다 켠 뒤 승인 이어 가기", proc.returncode == 0 and "RESUMED_AFTER_RESTART ok" in proc.stdout, last[:70]))
    return out


STAGES = {
    "S1": ("스키마 · CSV 적재", s1), "S2": ("변경 요청 심사 (SQL)", s2), "S3": ("반영과 반려 (트랜잭션)", s3),
    "S4": ("규정 검색 (pgvector)", s4), "S5": ("도구 · 승인 조건 · 에이전트", s5), "S6": ("PostgreSQL 체크포인터 · 재개", s6),
    "S7": ("서버 수명 주기 · 요청 계약 · 인증", s7), "S8": ("소유권과 승인 권한", s8), "S9": ("심사 시작 · SSE 스트림", s9),
    "S10": ("상태 조회 · 승인/반려 · 중복 방지", s10), "S11": ("API 계약 인수 · 서버 재시작 뒤 재개", s11),
}


def redact(text: str) -> str:
    """오류 문장에 키 조각이 섞여 나오지 않게 가립니다."""
    return re.sub(r"sk-[A-Za-z0-9_\-*]+", "sk-…", text)


def main() -> int:
    parser = argparse.ArgumentParser(description="Unit 09 별책 미션 인수 기준 검사")
    parser.add_argument("--stage", default="", help="S1~S11 중 하나만 검사")
    args = parser.parse_args()
    chosen = [args.stage.upper()] if args.stage else list(STAGES)
    try:
        require_api_key()
    except RuntimeError:
        print(f"검사를 시작하지 못했습니다. {KEY_HELP}")
        return 2
    print(f"검사 대상: {HERE.name}/schedule_*.py  (PostgreSQL 스키마 {SCHEMA} · 실제 모델 {MODEL_NAME} · OPENAI_API_KEY 필요)")
    print("〔대본 주입〕 표시는 모델을 부르지 않고, 미리 적어 둔 도구 호출로 방어선을 찔러 본 검사입니다.")
    try:
        core.init_schema(SCHEMA, reset=True)
    except Exception as exc:
        print(f"\nPostgreSQL에 연결할 수 없습니다 — {type(exc).__name__}: {str(exc)[:120]}")
        print("본 교재의 실습 컨테이너가 켜져 있는지 확인하세요(127.0.0.1:15432). 다른 주소는 환경변수 COURSE_POSTGRES_URI로 지정합니다.")
        return 2
    total = passed = 0
    todo: list[str] = []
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
            passed += ok
            print(f"  {'✓' if ok else '✗'}  {label}" + (f"  ·  {detail}" if detail else ""))
    print(f"\n인수 기준 {passed}/{total} 통과" + (f" · 미구현 또는 오류 단계: {', '.join(todo)}" if todo else " · 모든 단계 구현됨"))
    direct = METER.since(0)
    calls = direct["model_calls"] + API_USAGE["model_calls"]
    if calls or EMBED_USAGE:
        print(f"실제 사용량(이 프로세스가 확인한 것): 모델 {MODEL_NAME} · 호출 {calls}회 · "
              f"입력 {direct['input_tokens'] + API_USAGE['input_tokens']:,} / 출력 {direct['output_tokens'] + API_USAGE['output_tokens']:,} 토큰 · "
              f"모델 응답 대기 {(direct['latency_ms'] + API_USAGE['latency_ms']) / 1000:.1f}초(실측)")
        print(f"                                    {embed_usage_line()}")
        print("  (S11이 따로 띄우는 서버 프로세스의 호출은 여기에 들어가지 않습니다. 금액은 계산하지 않습니다.)")
    else:
        print("실제 사용량: 모델을 부른 검사가 아직 없습니다(앞 단계를 구현하면 호출이 시작됩니다).")
    return 0 if passed == total and not todo else 1


if __name__ == "__main__":
    raise SystemExit(main())
