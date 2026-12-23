# %% [markdown]
# # Unit 13 별책 미션 해설 · 편성 변경 승인 API
#
# **실습 순서** — 73~78일에 영속화와 FastAPI를 다룹니다. S11에서 동료에게 API 주소와 요청 예시를 전달하고 같은 응답을 확인합니다. 콘솔은 선택 도구이며 제출물은 API 호출 기록입니다.
#
# **실행 기록 안내** — 배포된 참조 노트북의 저장 출력은 모델 전환 전 기록입니다. 다시 실행하면 모델 이름과 응답, 사용량이 달라질 수 있습니다.
#
# 완성본(`schedule_core.py` → `schedule_agent.py` → `schedule_api.py`)을 단계 순서대로 실행한 기록입니다.
# PostgreSQL은 본 교재의 실습 컨테이너(127.0.0.1:15432)를 쓰고, 이 노트북 전용 스키마 `pb_u09_nb`를 새로 만들어 씁니다.
#
# 이 노트북은 **실제 OpenAI API**를 부릅니다. 채팅 모델(`gpt-6-luna`)이 도구 호출과 답을 정하고, 임베딩 모델(`text-embedding-3-small`)이
# 규정 검색용 벡터를 만듭니다. `OPENAI_API_KEY`가 없으면 첫 셀에서 멈춥니다. 모델의 문장은 다시 실행하면 조금씩 달라질 수 있습니다.
# 그래서 각 셀은 문장보다 **도구 호출 순서와 DB에 남은 결과**를 함께 보여 줍니다. 토큰 수와 응답 대기 시간은 실제로 쓴 값입니다(금액은 계산하지 않습니다).

# %%
import asyncio
import json
import os
import subprocess
import sys
import warnings

warnings.filterwarnings("ignore")
SCHEMA = "pb_u09_nb"
os.environ["PB_U09_SCHEMA"] = SCHEMA

import schedule_agent as sa
import schedule_core as core
from schedule_model import EMBED_MODEL, EMBED_USAGE, MODEL_NAME, UsageMeter, embed_usage_line, make_schedule_model, require_api_key

require_api_key()  # 키가 없으면 여기서 RuntimeError로 멈춥니다. 값은 출력하지 않습니다.
METER = UsageMeter()  # 이 노트북이 직접 부른 모델 호출(S5·S6)이 쌓입니다
API_USED = []  # API 응답(done 프레임 · /resume)에 실려 온 사용량
print("채팅 모델:", MODEL_NAME, "· 임베딩 모델:", EMBED_MODEL)
TRUTH = json.loads((core.DATA_DIR / "ground_truth.json").read_text(encoding="utf-8"))
print("스키마 초기화:", core.reset_database(SCHEMA))

# %% [markdown]
# ## S1. 스키마와 적재 — 시각은 timestamp로
#
# CSV에서는 날짜(`2027-04-09`)와 시각(`10:00`)이 따로 떨어진 문자열입니다. 그대로 넣으면 "겹치는가", "몇 분 떨어졌는가"를
# SQL로 계산할 수 없습니다. 적재할 때 `timestamp` 한 칸으로 합칩니다. 빈 칸은 빈 문자열이 아니라 `NULL`이어야 합니다.

# %%
with core.connect(SCHEMA) as conn:
    cols = conn.execute(
        "SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = %s AND table_name = 'slots' ORDER BY ordinal_position",
        [SCHEMA]).fetchall()
    print("slots 열:", ", ".join(f"{c['column_name']}({c['data_type'].split()[0]})" for c in cols))
    for row in conn.execute("SELECT slot_id, to_char(start_at, 'MM-DD HH24:MI') AS start, to_char(end_at, 'HH24:MI') AS \"end\", channel, program, status"
                            " FROM slots WHERE start_at::date = '2027-04-08' ORDER BY channel, start_at"):
        print("  ", row["slot_id"], row["start"], "~", row["end"], row["channel"], row["program"], f"[{row['status']}]")
    print("pending 요청:", [r["cr_id"] for r in conn.execute("SELECT cr_id FROM change_requests WHERE status = 'pending' ORDER BY 1")])
    print("취소 요청의 새 시각:", conn.execute("SELECT new_start FROM change_requests WHERE cr_id = 'CR-0408-06'").fetchone())

# %% [markdown]
# ## S2. 변경 요청 심사 — 이웃 편성을 SQL로 찾는다
#
# 심사의 핵심은 "옮겨 갈 자리의 같은 채널·같은 날에 누가 있는가"입니다. 한 번의 SQL로 이웃마다
# `overlaps`(겹침)과 `gap_min`(간격)을 계산해 오면, 파이썬에서는 사유 코드만 붙이면 됩니다.
#
# 겹침 조건은 `새 시작 < 이웃 끝 AND 이웃 시작 < 새 끝`입니다. 등호가 없어서, 한 편성이 끝나는 시각에 다음 편성이
# 시작하는 것은 겹침이 아닙니다(규정 제2조).

# %%
print(core.NEIGHBOR_SQL)
with core.connect(SCHEMA) as conn:
    cr = conn.execute("SELECT * FROM change_requests WHERE cr_id = 'CR-0408-04'").fetchone()
    (slot_id, (new_start, new_end)), = core.planned_moves(conn, cr).items()
    print(f"CR-0408-04: {slot_id}를 {new_start:%m-%d %H:%M}~{new_end:%H:%M}로 옮기려 함 → 그 자리의 이웃")
    for o in conn.execute(core.NEIGHBOR_SQL, {"new_start": new_start, "new_end": new_end, "channel": "LIVE-A", "moving": [slot_id]}):
        print(f"   {o['slot_id']} team={o['team_id']} status={o['status']:9s} overlaps={o['overlaps']} gap_min={int(o['gap_min'])}")

# %%
print(f"{'요청':11s} | {'판정':14s} | 사유                                  | 정답과 같음")
print("-" * 84)
with core.connect(SCHEMA) as conn:
    for cr_id, want in TRUTH["change_request_expected"].items():
        got = core.judge_change_request(conn, cr_id)
        same = (got["verdict"], got["reasons"]) == (want["verdict"], want["reasons"])
        print(f"{cr_id:11s} | {got['verdict']:14s} | {', '.join(got['reasons']) or '-':36s} | {same}")

# %% [markdown]
# **읽는 법** — CR-0408-04는 겹치지는 않지만(18:05~18:55 vs 19:00~) 다른 팀 편성과 5분밖에 떨어지지 않아 `GAP`으로 거절입니다.
# CR-0408-03은 승인 대상(24시간 미만)이기도 하지만, 점검 구간과 겹치므로 **거절이 먼저**입니다(제5조 5항).
# CR-0408-02의 23.7시간은 "지금"이 아니라 요청 접수 시각 기준입니다. 그래서 언제 다시 실행해도 같은 값이 나옵니다.

# %% [markdown]
# ## S3. 반영과 반려 — 한 트랜잭션, 한 번만
#
# 반영은 세 군데를 바꿉니다: 편성표(`slots`), 요청 상태(`change_requests`), 변경 기록(`audit_log`).
# 셋 중 하나만 바뀐 상태가 남으면 안 되므로 `with conn.transaction():` 한 블록에 넣습니다.

# %%
def snapshot(label: str) -> None:
    with core.connect(SCHEMA) as conn:
        slot = core.slot_row(conn, "BS-0409-01")["start_at"]
        cr = conn.execute("SELECT status, decided_by FROM change_requests WHERE cr_id = 'CR-0408-02'").fetchone()
        audit = conn.execute("SELECT count(*) AS n FROM audit_log WHERE cr_id = 'CR-0408-02'").fetchone()["n"]
    print(f"{label:24s} | 편성 시작 {slot} | 요청 {cr['status']:8s} 결정자 {str(cr['decided_by']):11s} | 변경 기록 {audit}건")


snapshot("처음")
with core.connect(SCHEMA) as conn:
    print("  →", core.apply_change(conn, "CR-0408-02", actor="u_sched_taeyang"))
snapshot("승인자 없이 반영 시도")
with core.connect(SCHEMA) as conn:
    print("  →", core.apply_change(conn, "CR-0408-02", actor="u_sched_taeyang", approved_by="u_mgr_bora"))
snapshot("승인자와 함께 반영")
with core.connect(SCHEMA) as conn:
    print("  →", core.apply_change(conn, "CR-0408-02", actor="u_sched_taeyang", approved_by="u_mgr_bora"))
snapshot("같은 요청을 한 번 더")

# %% [markdown]
# 코드가 틀려서 두 번째 기록을 넣으려 해도 DB가 막습니다. `audit_log (cr_id)`에 유일 인덱스가 걸려 있기 때문입니다(제6조).
# 그리고 트랜잭션 안에서 오류가 나면 그 블록의 변경은 모두 취소됩니다.

# %%
import psycopg

try:
    with core.connect(SCHEMA) as conn:
        with conn.transaction():
            conn.execute("UPDATE slots SET start_at = start_at - interval '2 hours', end_at = end_at - interval '2 hours' WHERE slot_id = 'BS-0409-01'")
            conn.execute("INSERT INTO audit_log (cr_id, action, actor, detail) VALUES ('CR-0408-02', 'APPLIED', 'u_bug', '{}')")
except psycopg.errors.UniqueViolation as exc:
    print("DB가 거부:", type(exc).__name__, "—", str(exc).splitlines()[0])
snapshot("실패한 트랜잭션 뒤")

# %% [markdown]
# **읽는 법** — 실패한 블록 안에서 편성 시각을 2시간 당겼지만, 뒤이은 기록 삽입이 실패하면서 시각 변경도 함께 취소됐습니다(09:00 그대로).
#
# 반영 직전에는 **다시 심사**합니다. 승인을 기다리는 동안 편성표가 바뀌었을 수 있기 때문입니다.

# %%
core.reset_database(SCHEMA)
with core.connect(SCHEMA) as conn:
    print("처음 심사  :", core.judge_change_request(conn, "CR-0408-01")["verdict"])
    conn.execute("INSERT INTO slots VALUES ('BS-0410-99', '2027-04-10 16:30', '2027-04-10 17:00', 'LIVE-B', '긴급 점검', 'STAFF', 'blocked', '별관 스튜디오')")
with core.connect(SCHEMA) as conn:
    print("그사이 점검 구간이 생긴 뒤 반영:", core.apply_change(conn, "CR-0408-01", actor="u_sched_taeyang"))

# %% [markdown]
# ## S4. 규정 검색 — pgvector의 `<=>`
#
# 조문 6개를 벡터와 함께 넣고, 질문 벡터와 코사인 거리가 가까운 순서로 꺼냅니다. 벡터는 **실제 임베딩 API**(`text-embedding-3-small`,
# `dimensions=256`)가 만듭니다. 조문 6개는 색인할 때 한 번의 호출로, 질문은 검색할 때마다 한 번씩 보냅니다.

# %%
core.reset_database(SCHEMA)
with core.connect(SCHEMA) as conn:
    info = conn.execute("SELECT count(*) AS n, min(vector_dims(embedding)) AS dims FROM policy_chunks").fetchone()
    print(f"policy_chunks: {info['n']}행 · {info['dims']}차원")
    for q in ["점검 시간과 겹치는 변경이 되나요?", "방송 하루 전에 시간을 바꾸려면 누구 승인이 필요한가요?", "변경 기록은 어디에 남기나요?",
              "서로 다른 팀 사이에 몇 분 비워야 하나요?", "출연료는 얼마까지 지급하나요?"]:
        res = core.search_policy(conn, q)
        if res["hits"]:
            top = res["hits"][0]
            print(f"Q. {q}\n   → {top['article']} {top['title']} (거리 {top['distance']}) | {top['body'].splitlines()[0][:46]}")
        else:
            near = core.search_policy(conn, q, k=1, max_distance=2.0)["hits"][0]
            print(f"Q. {q}\n   → 검색 결과 없음 | 가장 가까운 {near['article']}도 거리 {near['distance']} | {res['note']}")
print(embed_usage_line())

# %% [markdown]
# **읽는 법** — 앞의 세 질문은 조문과 표현이 가까워 거리 0.3~0.45로 맞는 조문이 나옵니다. 마지막 질문은 규정에 없는 내용이고,
# 가장 가까운 조문도 기준(`max_distance=0.5`)보다 멀어서 빈 결과를 돌려줍니다.
#
# 넷째 질문을 보세요. 제3조(전환 간격)에 답이 있는 질문인데, 표현이 달라서("비워야" ↔ "전환 간격") 거리가 기준을 넘었고 "규정에 없음"이 됐습니다.
# 가장 가까운 조문은 제3조로 맞게 찾았지만, 규정 밖 질문(출연료)의 거리와 거의 같습니다. **거리 기준 하나로는 이 둘을 가를 수 없습니다.**
# 기준을 0.6으로 올리면 넷째 질문은 살아나지만 출연료 질문에 제5조가 붙습니다. 256차원으로 줄인 작은 임베딩과 짧은 조문 6개라는 조건에서 실제로 잰 결과입니다.
# 이 미션은 "없는 것을 있다고 답하지 않는 쪽"을 골랐습니다. 반대쪽이 필요하면 질문 모음을 만들어 기준을 다시 재거나, 차원을 늘리거나, 검색 결과를 모델이 한 번 더 걸러 보게 합니다.

# %% [markdown]
# ## S5. 도구 · 승인 조건 · 에이전트
#
# 데이터 계층을 도구 4개로 감쌉니다. `apply_schedule_change`에는 사람 승인 미들웨어를 걸되, **심사 결과가 `needs_approval`일 때만** 멈춥니다.
# 누가 부르는지는 모델 인자가 아니라 실행 컨텍스트(`ReviewContext`)로 들어옵니다.

# %%
from langgraph.checkpoint.memory import InMemorySaver

SCHED = sa.ReviewContext(user_id="u_sched_taeyang", role="scheduler")
MANAGER = sa.ReviewContext(user_id="u_mgr_bora", role="manager")


def start_of(slot_id: str) -> str:
    with core.connect(SCHEMA) as conn:
        return core.slot_row(conn, slot_id)["start_at"]


def brief_results(run: dict) -> str:
    """도구가 돌려준 결과에서 판정에 쓰는 값만 뽑습니다."""
    parts = []
    for r in run["results"]:
        value = r.get("verdict") or ("applied" if r.get("applied") else "rejected" if r.get("rejected") else r.get("reason") or r.get("text", "")[:30])
        parts.append(f"{r['tool'].split('_')[0]}={value}")
    return ", ".join(parts)


agent = sa.build_agent(make_schedule_model(METER), InMemorySaver(), SCHEMA)
for cr_id in ["CR-0408-01", "CR-0408-03", "CR-0408-02"]:
    mark = METER.mark()
    r = sa.run_review(agent, f"mem-{cr_id}", f"{cr_id} 심사해 줘", SCHED)
    print(f"{cr_id} | 도구: {' → '.join(r['tools'])} | 결과: {brief_results(r)} | 멈춤: {r['paused']}")
    print(f"   모델의 답: {' '.join(r['answer'].split()) or '(멈춘 상태라 아직 답이 없습니다)'}")
    print(f"   {METER.line(mark)}")
print("CR-0408-02의 편성(BS-0409-01) 시작:", start_of("BS-0409-01"), "← 승인 전이라 그대로")

# %% [markdown]
# 권한 없는 사람이 이 대기를 재개하면 어떻게 될까요? 미들웨어는 "누가 승인했는지"를 모릅니다. 그래서 도구가 한 번 더 확인합니다.

# %%
r = sa.decide_review(agent, "mem-CR-0408-02", {"type": "approve"}, SCHED)
print("도구:", " → ".join(r["tools"]), "| 결과:", brief_results(r))
print("모델의 답:", " ".join(r["answer"].split()))
with core.connect(SCHEMA) as conn:
    print("요청 상태:", conn.execute("SELECT status FROM change_requests WHERE cr_id = 'CR-0408-02'").fetchone()["status"], "| 편성:", start_of("BS-0409-01"))
print("※ 편성표는 지켰지만, 이 스레드의 승인 대기는 사라졌습니다:", sa.pending_review(agent, "mem-CR-0408-02"))

# %% [markdown]
# **읽는 법** — 도구가 `NOT_APPROVER`로 막아 줘서 편성표와 요청 상태는 그대로입니다. 하지만 대기 자체가 소모됐습니다. 그래서 API 계층(S8·S10)에서는
# **재개하기 전에** 권한을 확인해 403으로 돌려보냅니다. 도구의 확인은 마지막 방어선이고, 첫 방어선은 API입니다.
#
# ### 실제 모델은 가끔 순서를 틀립니다 — 방어선만 따로 찔러 보기
#
# 이 미션을 실제 모델로 옮기면서 실제로 본 일입니다. `NOT_APPROVER`를 받은 모델이 "그러면 반려로 기록하자"며 `reject_change_request`를
# 부른 적이 있습니다. 권한 없는 사람의 대화에서 승인 대상 요청이 반려로 닫힐 뻔했습니다. 프롬프트를 고쳤지만, 프롬프트는 부탁일 뿐입니다.
# 그래서 반려 도구에도 확인을 넣었습니다: 규정을 통과한 요청은 편성 책임자만 반려할 수 있습니다.
#
# 실제 모델에게 "일부러 틀려 봐"라고 시킬 수는 없으므로, 아래 셀은 **모델을 부르지 않고** 잘못된 도구 호출을 미리 적어 넣습니다
# (`langchain_lecture.fakes.scripted`). 출력의 〔대본 주입〕은 "모델의 답이 아니라 우리가 적어 넣은 호출"이라는 표시입니다.

# %%
from langchain_lecture.fakes import scripted

skip_judge = sa.build_agent(scripted(("apply_schedule_change", {"cr_id": "CR-0408-05"}), "(대본 끝)"), InMemorySaver(), SCHEMA)
r = sa.run_review(skip_judge, "inj-1", "CR-0408-05 심사해 줘", SCHED)
print("〔대본 주입〕 심사 없이 바로 반영 호출 → 멈춤:", r["paused"], "| 편성(BS-0411-02):", start_of("BS-0411-02"))

wrong_reject = sa.build_agent(scripted(("reject_change_request", {"cr_id": "CR-0408-05", "reason": "편성 책임자 반려: (지어낸 사유)"}), "(대본 끝)"),
                              InMemorySaver(), SCHEMA)
r = sa.run_review(wrong_reject, "inj-2", "CR-0408-05 심사해 줘", SCHED)
with core.connect(SCHEMA) as conn:
    status = conn.execute("SELECT status FROM change_requests WHERE cr_id = 'CR-0408-05'").fetchone()["status"]
print("〔대본 주입〕 권한 없는 대화에서 반려 호출 → 결과:", brief_results(r), "| 요청 상태:", status)

# %% [markdown]
# **읽는 법** — 첫째는 미들웨어의 `when` 조건이 심사 여부와 상관없이 DB를 다시 보고 멈춘 것이고, 둘째는 반려 도구가 역할을 보고 거부한 것입니다.
# 둘 다 모델이 무엇을 부르든 결과가 같습니다. 모델의 판단이 틀릴 수 있다는 전제에서 규칙을 코드 쪽에 둡니다.

# %% [markdown]
# ## S6. PostgreSQL 체크포인터 — 프로세스가 바뀌어도 이어 간다
#
# `InMemorySaver`는 프로세스가 끝나면 사라집니다. `PostgresSaver`로 바꾸면 멈춘 상태가 테이블에 남습니다.
# 아래에서 첫 번째 `with` 블록을 닫는 것은 서버를 끄는 것과 같습니다. 두 번째 블록은 접속도 에이전트 객체도 새것입니다.

# %%
core.reset_database(SCHEMA)
with sa.open_checkpointer(SCHEMA) as saver:
    agent = sa.build_agent(make_schedule_model(METER), saver, SCHEMA)
    r = sa.run_review(agent, "persist-1", "CR-0408-02 심사해 줘", SCHED)
    print("① 첫 접속 | 멈춤:", r["paused"], "| 대기:", sa.pending_review(agent, "persist-1")["args"])

with core.connect(SCHEMA) as conn:
    tables = [t["tablename"] for t in conn.execute("SELECT tablename FROM pg_tables WHERE schemaname = %s AND tablename LIKE 'checkpoint%%' ORDER BY 1", [SCHEMA])]
    rows = conn.execute("SELECT count(*) AS n FROM checkpoints WHERE thread_id = 'persist-1'").fetchone()["n"]
print("② 접속을 닫은 뒤 DB |", ", ".join(tables), f"| 이 스레드의 체크포인트 {rows}행")

with sa.open_checkpointer(SCHEMA) as saver2:
    agent2 = sa.build_agent(make_schedule_model(METER), saver2, SCHEMA)
    print("③ 새 접속 | 대기:", sa.pending_review(agent2, "persist-1")["action"], "| 편성:", start_of("BS-0409-01"))
    done = sa.decide_review(agent2, "persist-1", {"type": "approve"}, MANAGER)
    print("④ 새 접속에서 승인 | 결과:", brief_results(done), "| 편성:", start_of("BS-0409-01"))
    print("   모델의 답:", " ".join(done["answer"].split()))
    print("   남은 대기:", sa.pending_review(agent2, "persist-1"))

# %% [markdown]
# ## S7. 서버 수명 주기 · 요청 계약 · 인증
#
# 이제 에이전트를 FastAPI로 내놓습니다. 노트북에서는 서버 프로세스를 띄우지 않고, 앱 객체에 직접 요청을 넣는 방식
# (`httpx.ASGITransport`)으로 같은 코드를 실행합니다. `lifespan`이 켜질 때 한 번 모델을 준비하고(API 키 확인) 체크포인터를 열어 에이전트를 조립합니다.
# 키가 없으면 여기서 `RuntimeError`가 나고 서버는 켜지지 않습니다. `/health`의 `model`은 서버가 실제로 부르는 모델 이름입니다.

# %% [async]
r'''
import httpx

import schedule_api as api

core.reset_database(SCHEMA)
lifespan = api.app.router.lifespan_context(api.app)
await lifespan.__aenter__()  # 서버가 켜질 때 일어나는 일 (끝에서 __aexit__로 닫습니다)
client = httpx.AsyncClient(transport=httpx.ASGITransport(app=api.app), base_url="http://api", timeout=120)
H_SCHED, H_MANAGER, H_LEAD = {"X-User-Id": "u_sched_taeyang"}, {"X-User-Id": "u_mgr_bora"}, {"X-User-Id": "u_yuna"}


def brief(res: httpx.Response) -> str:
    body = res.json()
    detail = body.get("detail") if isinstance(body, dict) else None
    if isinstance(detail, dict):
        return f"HTTP {res.status_code} {detail['code']} · {detail['message']}"
    if isinstance(detail, list):
        return f"HTTP {res.status_code} 계약 위반 · {detail[0]['loc'][-1]}: {detail[0]['msg']}"
    return f"HTTP {res.status_code}"


print("GET /health            →", (await client.get("/health")).json())
print("헤더 없이 /api/me      →", brief(await client.get("/api/me")))
print("없는 사용자            →", brief(await client.get("/api/me", headers={"X-User-Id": "u_ghost"})))
print("편성 책임자            →", (await client.get("/api/me", headers=H_MANAGER)).json())
print("요청 번호 형식 오류    →", brief(await client.post("/api/reviews", json={"cr_id": "CR-408-2"}, headers=H_SCHED)))
print("허용하지 않는 결정     →", brief(await client.post("/api/reviews/rv-x/resume", json={"type": "edit"}, headers=H_MANAGER)))
'''

# %% [markdown]
# **읽는 법** — 422 두 건은 우리 코드가 실행되기 전에 Pydantic 모델(`ReviewCreate`, `Decision`)이 막은 것입니다.
# 401은 `require_user` 의존성이 막았습니다. 엔드포인트 함수 본문에는 형식·인증 검사가 한 줄도 없습니다.

# %% [markdown]
# ## S9. 심사 시작과 SSE 스트림
#
# (S8의 소유권 확인 함수는 S10에서 함께 봅니다.) 심사 스레드를 만들고 스트림을 엽니다. 응답 본문은 `data: {JSON}` 한 줄과 빈 줄이 반복되는 글입니다.
#
# `token` 프레임은 흉내가 아닙니다. `agent.astream(..., stream_mode=["updates", "messages"])`의 `messages` 쪽에서 모델이 내보내는 조각을
# 받는 대로 한 프레임씩 보냅니다. 마지막 `done` 프레임에는 이 요청이 실제로 쓴 토큰 수와 모델 응답 대기 시간이 실립니다.

# %% [async]
r'''
res = await client.post("/api/reviews", json={"cr_id": "CR-0408-01"}, headers=H_SCHED)
t1 = res.json()["thread_id"]
print("POST /api/reviews →", res.status_code, {**res.json(), "thread_id": t1[:14] + "…"})
stream = await client.post(f"/api/reviews/{t1}/stream", headers=H_SCHED)
print("Content-Type:", stream.headers["content-type"])
print("--- 응답 본문 그대로(앞 5프레임) ---")
print("\n".join(stream.text.replace(t1, "rv-CR-0408-01-…").split("\n\n")[:5]))
frames = [json.loads(line[6:]) for line in stream.text.splitlines() if line.startswith("data: ")]
print("--- 프레임 종류 순서(연속한 같은 종류는 한 번만) ---")
print(" → ".join(dict.fromkeys(f["type"] for f in frames)))
tokens = [f["text"] for f in frames if f["type"] == "token"]
print(f"token 프레임 {len(tokens)}개 · 앞 6개: {tokens[:6]}")
print("token을 이으면:", "".join(tokens).strip())
API_USED.append(frames[-1]["usage"])
print("done 프레임의 usage:", frames[-1]["usage"])
'''

# %% [async]
r'''
res = await client.post("/api/reviews", json={"cr_id": "CR-0408-02"}, headers=H_SCHED)
t2 = res.json()["thread_id"]
stream = await client.post(f"/api/reviews/{t2}/stream", headers=H_SCHED)
frames = [json.loads(line[6:]) for line in stream.text.splitlines() if line.startswith("data: ")]
API_USED.append(frames[-1]["usage"])
for f in frames[1:]:
    shown = {k: v for k, v in f.items() if k not in ("thread_id",)}
    if f["type"] == "interrupt":
        shown["pending"] = {k: v for k, v in f["pending"].items() if k != "interrupt_id"}
    print(json.dumps(shown, ensure_ascii=False)[:150])
print("편성(BS-0409-01):", start_of("BS-0409-01"), "← 스트림은 끝났지만 반영 전")
print("같은 요청을 또 심사    →", brief(await client.post("/api/reviews", json={"cr_id": "CR-0408-02"}, headers=H_SCHED)).replace(t2, "rv-CR-0408-02-…"))
print("멈춘 스레드에 또 스트림 →", brief(await client.post(f"/api/reviews/{t2}/stream", headers=H_SCHED)))
print("이미 결정된 요청       →", brief(await client.post("/api/reviews", json={"cr_id": "CR-0407-01"}, headers=H_SCHED)))
'''

# %% [markdown]
# **읽는 법** — 승인 대상의 스트림은 `interrupt` 프레임 뒤 `done(status=interrupted)`로 **정상 종료**합니다. 연결을 붙잡고 사람을 기다리지 않습니다.
# 승인이 한 시간 뒤에 와도, 그사이 서버가 재시작돼도 상관없습니다. 이어 가는 것은 별도의 요청(`/resume`)입니다.

# %% [markdown]
# ## S8 · S10. 소유권, 승인 권한, 중복 방지
#
# 같은 스레드를 세 사람이 건드려 봅니다. 주인(편성 담당), 다른 팀장, 편성 책임자.

# %% [async]
r'''
state = (await client.get(f"/api/reviews/{t2}", headers=H_SCHED)).json()
print("주인이 상태 조회          → HTTP 200", state["status"], "· 대기 도구", state["pending"]["action"])
print("다른 팀장이 상태 조회     →", brief(await client.get(f"/api/reviews/{t2}", headers=H_LEAD)))
print("없는 스레드               →", brief(await client.get("/api/reviews/rv-none", headers=H_MANAGER)))
print("주인(권한 없음)이 승인    →", brief(await client.post(f"/api/reviews/{t2}/resume", json={"type": "approve"}, headers=H_SCHED)))
print("   그 뒤에도 대기가 남아 있는가:", (await client.get(f"/api/reviews/{t2}", headers=H_MANAGER)).json()["status"])
inbox = (await client.get("/api/inbox", headers=H_MANAGER)).json()
print("편성 책임자의 대기함      →", [(i["cr_id"], i["reasons"]) for i in inbox])
'''

# %% [async]
r'''
res = await client.post(f"/api/reviews/{t2}/resume", json={"type": "approve"}, headers=H_MANAGER)
body = res.json()
print("편성 책임자가 승인 → HTTP", res.status_code, "| 요청", body["change_request"]["status"], "| 결정자", body["change_request"]["decided_by"])
print("   모델의 답:", " ".join(body["answer"].split()))
print("   이 결정에 쓴 실제 사용량:", body["usage"])
API_USED.append(body["usage"])
print("같은 승인을 한 번 더 →", brief(await client.post(f"/api/reviews/{t2}/resume", json={"type": "approve"}, headers=H_MANAGER)))
'''

# %% [markdown]
# 버튼을 두 번 빠르게 누른 상황도 만들어 봅니다. 두 요청을 **동시에** 보냅니다.

# %% [async]
r'''
async def pause_at_approval(cr_id: str) -> str:
    """심사 스레드를 만들고 승인 대기까지 진행합니다(실제 모델 호출 2번: 심사 → 반영 시도)."""
    thread_id = (await client.post("/api/reviews", json={"cr_id": cr_id}, headers=H_SCHED)).json()["thread_id"]
    text = (await client.post(f"/api/reviews/{thread_id}/stream", headers=H_SCHED)).text
    API_USED.append(json.loads(text.strip().splitlines()[-1][6:])["usage"])
    return thread_id


t5 = await pause_at_approval("CR-0408-05")
a, b = await asyncio.gather(client.post(f"/api/reviews/{t5}/resume", json={"type": "approve"}, headers=H_MANAGER),
                            client.post(f"/api/reviews/{t5}/resume", json={"type": "approve"}, headers=H_MANAGER))
print("동시에 보낸 두 승인 →", sorted([brief(a).split(" · ")[0], brief(b).split(" · ")[0]]))
API_USED.extend(r.json()["usage"] for r in (a, b) if r.status_code == 200)
with core.connect(SCHEMA) as conn:
    print("CR-0408-05 변경 기록:", conn.execute("SELECT count(*) AS n FROM audit_log WHERE cr_id = 'CR-0408-05'").fetchone()["n"], "건")
    print("맞바꿈 결과: BS-0411-02 →", core.slot_row(conn, "BS-0411-02")["start_at"], "/ BS-0410-02 →", core.slot_row(conn, "BS-0410-02")["start_at"],
          "(BS-0410-02는 앞에서 CR-0408-01로 16:00이 된 상태였습니다)")
'''

# %% [markdown]
# 반려도 확인합니다. 내용을 처음으로 되돌린 뒤(`/api/admin/reset`) 같은 요청을 반려합니다.

# %% [async]
r'''
print("초기화:", (await client.post("/api/admin/reset", headers=H_MANAGER)).json())
t5 = await pause_at_approval("CR-0408-05")
res = await client.post(f"/api/reviews/{t5}/resume", json={"type": "reject", "message": "토요일 생방송 인력 부족"}, headers=H_MANAGER)
API_USED.append(res.json()["usage"])
print("반려 → HTTP", res.status_code, "| 요청", res.json()["change_request"]["status"], "| 결정자", res.json()["change_request"]["decided_by"])
print("   모델의 답:", " ".join(res.json()["answer"].split()))
with core.connect(SCHEMA) as conn:
    print("편성 그대로:", core.slot_row(conn, "BS-0411-02")["start_at"], "/", core.slot_row(conn, "BS-0410-02")["start_at"])
    print("기록:", [(r["action"], r["actor"], r["detail"]) for r in conn.execute("SELECT action, actor, detail FROM audit_log")])

print("서버 누적 사용량(GET /api/usage):", (await client.get("/api/usage", headers=H_MANAGER)).json())
await client.aclose()
_ = await lifespan.__aexit__(None, None, None)  # 서버가 꺼질 때 일어나는 일
'''

# %% [markdown]
# **읽는 법** — 사람이 반려하면 미들웨어가 반영 도구를 실행하지 않고, 대신 "편성 책임자가 반영을 반려했습니다. 사유: …"라는 도구 메시지를 모델에게 돌려줍니다.
# 모델은 그 글을 읽고 `reject_change_request`를 불러 사유를 기록합니다. 변경 기록의 `actor`가 편성 책임자인 것은 `/resume`을 부른 사람의
# `ReviewContext`가 도구까지 전달됐기 때문입니다. 답 문장은 모델이 쓴 것이라 실행마다 조금 다르지만, 기록에 남는 값은 같습니다.

# %% [markdown]
# ## S11. API 인수와 서버 재시작
#
# 미션의 S11 명령으로 OpenAPI의 심사 경로와 편성 조회 응답(401·422·200)을 먼저 대조합니다. 아래 셀은 별도 스키마에서 실제 서버 재시작과 중복 승인 거절을 확인합니다.
#
# 위 셀들은 한 프로세스 안에서 실행했습니다. 마지막으로 **서버 프로세스(uvicorn)를 실제로 띄우고, SIGKILL로 죽이고, 새 프로세스로 다시 켠 뒤** 승인합니다.
# 제공 파일 `demo_restart_resume.py`가 그 순서를 그대로 실행합니다(전용 스키마 `pb_u09_restart`, 포트 18091).

# %%
env = {k: v for k, v in os.environ.items() if k != "PB_U09_SCHEMA"}
proc = subprocess.run([sys.executable, "demo_restart_resume.py"], capture_output=True, text=True, env={**env, "PYTHONWARNINGS": "ignore"}, timeout=300)
print(proc.stdout.strip())
print("종료 코드:", proc.returncode)

# %% [markdown]
# **읽는 법** — [5]가 핵심입니다. 서버 B는 서버 A와 메모리를 공유하지 않는 새 프로세스인데도 같은 스레드가 `interrupted`로 보입니다.
# 상태가 PostgreSQL에 있기 때문입니다. [7]의 409는 승인이 한 번만 반영된다는 뜻입니다.
#
# ## 직접 바꿔 보기
#
# 새 변경 요청을 하나 넣고 심사해 보세요. 시각을 바꿔 가며 `OVERLAP` · `GAP` · `UNDER_24H`가 어떻게 달라지는지 확인합니다.

# %%
NEW_START, NEW_END = "2027-04-10 10:30", "2027-04-10 11:30"  # 10:00~11:00 청춘 뉴스(T-04)와 겹치게 잡아 봤습니다
core.reset_database(SCHEMA)
with core.connect(SCHEMA) as conn:
    conn.execute("INSERT INTO change_requests (cr_id, slot_id, requested_by, kind, new_start, new_end, reason, status, requested_at)"
                 " VALUES ('CR-0408-90', 'BS-0411-01', 'u_seoyeon', 'move', %s, %s, '연습용 요청', 'pending', '2027-04-08 12:00')", [NEW_START, NEW_END])
    got = core.judge_change_request(conn, "CR-0408-90")
print(got["verdict"], got["reasons"], f"· 남은 시간 {got['hours_left']}시간")

# %% [markdown]
# ## 이 노트북이 실제로 쓴 양
#
# 위 셀들이 부른 실제 API 호출을 모은 값입니다. 토큰 수는 OpenAI 응답의 `usage`에서 읽었고, 대기 시간은 호출 시작부터 응답까지 잰 값입니다.
# 금액은 계산하지 않았습니다. 단가는 모델과 시기에 따라 달라지므로, 필요하면 그날의 가격표 단가를 아래 토큰 수에 곱하세요.

# %%
direct = METER.since(0)
via_api = {k: sum(u[k] for u in API_USED) for k in ("model_calls", "input_tokens", "output_tokens", "latency_ms")}
print(f"직접 부른 에이전트(S5·S6) : 호출 {direct['model_calls']}회 · 입력 {direct['input_tokens']:,} / 출력 {direct['output_tokens']:,} 토큰 · 응답 대기 {direct['latency_ms'] / 1000:.1f}초")
print(f"API를 거친 호출(S9·S10)   : 호출 {via_api['model_calls']}회 · 입력 {via_api['input_tokens']:,} / 출력 {via_api['output_tokens']:,} 토큰 · 응답 대기 {via_api['latency_ms'] / 1000:.1f}초")
print(embed_usage_line())
print("(S11의 서버 프로세스 두 개가 쓴 양은 그 셀의 출력에 따로 찍혀 있습니다.)")
