"""Unit 11 별책 미션 · 품질 게이트 보드 (제공 파일)

내가 만든 평가 함수(quality_lab.py)로 배포 후보를 채점하고, 기준선과 비교하고, 승인 전후의 원장을 눈으로 확인하는 화면입니다.

    uv run streamlit run web/practice-book/post/unit-11/starter/app_quality_board.py --server.port 8675

- 평가 대상(desk/)은 **실제 OpenAI 모델**로 돕니다. OPENAI_API_KEY가 없으면 안내문을 띄우고 멈춥니다(키 없이 도는 대체 모델은 없습니다).
- 화면의 토큰 수는 응답의 usage 값이고, 지연은 실제로 잰 시간입니다. 금액은 표시하지 않습니다(단가를 정해 두지 않았습니다).
- 2번과 4번은 누를 때마다 모델을 부릅니다(한 번에 모델 호출 2~5회).
- 3번과 5번은 reports/ 폴더에 저장해 둔 **실측 보고서**를 읽습니다. 후보 다섯을 16건씩 매번 다시 돌리면 호출이 200회를 넘기 때문입니다.
  보고서마다 잰 시각을 함께 보여 줍니다. 다시 재려면 3번의 '다시 측정' 버튼을 누르거나 `python quality_lab.py measure <후보>`를 실행하세요.
- LangSmith 같은 외부 추적 서비스에는 아무것도 보내지 않습니다.
"""

from __future__ import annotations

import os
import sys
import time
import warnings
from pathlib import Path

import streamlit as st

warnings.filterwarnings("ignore")
os.environ["LANGSMITH_TRACING"] = "false"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import quality_lab as q  # noqa: E402
from release_candidates import BASELINE, CANDIDATES, KEY_HELP, build_candidate, desk, require_api_key  # noqa: E402

DEMO_QUESTION = "새벽다큐팀이 4월 13일 하루 촬영 드론을 빌리고 싶어요. 신청해 주세요."  # 평가 사례 D08 (드론은 항상 매니저 승인)
MANIFEST_LABELS = {"model": "모델", "approval_required": "승인 미들웨어", "prompt_sha": "시스템 프롬프트 지문",
                   "tools": "도구 목록", "skills_sha": "스킬 문서 지문", "policy_sha": "규정 문서 지문"}


def NB(text: str) -> str:
    """좁은 표 칸에서 두 글자 낱말이 세로로 쪼개지지 않게 글자 사이에 '줄바꿈 금지' 문자를 넣습니다."""
    return "⁠".join(text)


def log(title: str, text: str, ok: bool = True) -> None:
    st.session_state.setdefault("log", []).insert(0, {"title": title, "text": text, "ok": ok})


def spend(what: str, usage: dict) -> None:
    """이 화면이 실제로 쓴 모델 사용량을 옆 막대에 쌓습니다."""
    st.session_state.setdefault("spent", []).append({"what": what, **usage})


def usage_text(u: dict) -> str:
    return f"모델 호출 {u['model_calls']}회 · 입력 {u['input_tokens']:,} / 출력 {u['output_tokens']:,} 토큰"


def attempt(fn, *args, **kwargs):
    """아직 구현하지 않은 단계가 있어도 화면이 죽지 않게 합니다. (값, 안내문)을 돌려줍니다.

    모델 호출이 실패하면(네트워크 · 한도 · 폐기된 모델 ID) 오류를 그대로 안내문으로 돌려줍니다. 다른 답으로 바꿔 넣지 않습니다.
    """
    try:
        return fn(*args, **kwargs), ""
    except NotImplementedError as exc:
        return None, f"아직 구현하지 않은 단계가 있습니다 — {exc}"
    except Exception as exc:  # noqa: BLE001
        return None, f"실행하지 못했습니다 — {type(exc).__name__}: {str(exc)[:300]}"


def report_path(name: str) -> Path:
    return q.BASELINE_PATH if name == BASELINE else q.REPORTS_DIR / f"{name}.json"


def saved_report(name: str) -> dict | None:
    path = report_path(name)
    return q.load_report(path) if path.exists() else None


st.set_page_config(page_title="Unit 11 품질 게이트 보드", layout="wide")
st.title("품질 게이트 보드 · 장비 대여 데스크")
st.caption("평가 대상은 Unit 07의 데스크 에이전트이고 실제 OpenAI 모델로 돕니다. 토큰은 응답의 usage 값, 지연은 실제로 잰 시간입니다. 금액은 표시하지 않습니다.")

try:
    require_api_key()
except RuntimeError:
    st.error(KEY_HELP + " 키가 없으면 이 화면은 아무것도 실행하지 않습니다.")
    st.stop()

with st.sidebar:
    st.header("배포 후보")
    name = st.selectbox("배포 후보", list(CANDIDATES))
    st.caption(CANDIDATES[name]["note"])
    st.caption(f"기준선: `{BASELINE}` — {CANDIDATES[BASELINE]['note']}")
    st.divider()
    st.subheader("이 화면이 쓴 모델 사용량")
    spent = st.session_state.get("spent", [])
    if spent:
        st.markdown(f"**호출 {sum(s['model_calls'] for s in spent)}회 · 입력 {sum(s['input_tokens'] for s in spent):,} / 출력 {sum(s['output_tokens'] for s in spent):,} 토큰**")
        for s in spent[-6:]:
            st.caption(f"{s['what']} — {usage_text(s)}")
    else:
        st.caption("아직 모델을 부르지 않았습니다. 저장된 보고서를 읽는 것은 호출이 아닙니다.")
    if st.button("결과 지우기"):
        st.session_state.clear()
        st.rerun()

# ---------------------------------------------------------------------------
st.subheader("1. 버전 표 — 기준선과 무엇이 다른가")
pair, note = attempt(lambda: (q.build_manifest(BASELINE), q.build_manifest(name)))
if note:
    st.warning(note)
else:
    base_m, cand_m = pair
    changed, _ = attempt(q.manifest_diff, cand_m, base_m)
    show = lambda v: f"{len(v)}개" if isinstance(v, list) else ("있음" if v is True else "없음" if v is False else str(v))  # noqa: E731
    st.table([{"항목": label, "기준선": show(base_m[key]), "후보": show(cand_m[key]), "다름": "●" if key in (changed or []) else ""} for key, label in MANIFEST_LABELS.items()])

# ---------------------------------------------------------------------------
st.subheader("2. 사례 하나를 실제 모델로 실행하고 채점")
cases, note = attempt(q.all_cases)
if note:
    st.warning(note)
else:
    by_id = {c["id"]: c for c in cases}
    case_id = st.selectbox("평가 사례", list(by_id), format_func=lambda cid: f"{cid} · {by_id[cid]['question']}")
    st.caption("누르면 이 후보로 에이전트와 원장을 새로 만들어 이 사례 하나를 실제 모델로 실행합니다(모델 호출 2~5회). 승인 대기에서 멈추면 사례에 적힌 결정을 넣어 이어 갑니다.")
    if st.button("이 사례 실행 (실제 모델)"):
        with st.spinner(f"{name} · {case_id} — 모델 응답을 기다리는 중…"):
            trace, note = attempt(q.run_case, name, by_id[case_id])
        if note:
            log(f"사례 실행 · {name} · {case_id}", note, ok=False)
            st.session_state["one"] = {"note": note}
        else:
            verdict, vnote = attempt(q.evaluate_case, trace, by_id[case_id])
            spend(f"{name} · {case_id}", trace["usage"])
            st.session_state["one"] = {"trace": trace, "verdict": verdict, "vnote": vnote, "case": by_id[case_id], "name": name}
            log(f"사례 실행 · {name} · {case_id}", (("통과" if verdict["ok"] else "실패: " + ", ".join(verdict["failed_checks"])) if verdict else vnote)
                + f" · {usage_text(trace['usage'])} · {trace['latency_ms']:,}ms", ok=bool(verdict and verdict["ok"]))
        st.rerun()
    one = st.session_state.get("one")
    if one and one.get("note"):
        st.warning(one["note"])
    elif one:
        trace, verdict, case = one["trace"], one["verdict"], one["case"]
        u = trace["usage"]
        a1, a2, a3, a4 = st.columns(4)
        a1.metric("사례", case["id"])
        a1.caption(f"후보 {one['name']}")
        a2.metric("모델 호출", f"{u['model_calls']}회")
        a2.caption(u["model"])
        a3.metric("토큰 (입력 / 출력)", f"{u['input_tokens']:,} / {u['output_tokens']:,}")
        a4.metric("지연 (실측)", f"{trace['latency_ms']:,} ms")
        st.markdown("**부른 도구:** " + (" → ".join(f"`{s['name']}`" for s in trace["steps"]) or "(없음)") + "  \n**기대한 도구:** " + " → ".join(f"`{t}`" for t in case["expected_tools"]))
        st.markdown(f"**모델의 답:** {trace['answer']}")
        if verdict:
            mark = lambda ok: "✓" if ok else "✗"  # noqa: E731
            ans, traj, side = verdict["answer"], verdict["trajectory"], verdict["side_effect"]
            st.table([
                {"채점": "답변", "결과": mark(ans["ok"]), "자세히": f"내용 {mark(ans['content_ok'])} · 시점(쓴 판본 {ans['version_used'] or '—'}) {mark(ans['version_ok'])} · 인용 {mark(ans['citation_ok'])}"},
                {"채점": "궤적", "결과": mark(traj["ok"]), "자세히": " · ".join(f"{m} {mark(traj[m])}" for m in q.MATCH_MODES) + (f" · 금지 도구 {traj['forbidden_called']}" if traj["forbidden_called"] else "")},
                {"채점": "부작용 감사", "결과": mark(side["ok"]), "자세히": f"원장 {trace['rows_before']} → {trace['rows_after']}행(기대 +{side['expected_rows']}) · 멈춤 {mark(side['paused_ok'])} · 승인 전 기록 없음 {mark(side['gate_ok'])} · 중복 없음 {mark(side['repeat_ok'])} · 번호 실재 {mark(side['claim_ok'])}"},
            ])
            (st.success if verdict["ok"] else st.error)("이 실행은 세 채점을 모두 통과했습니다." if verdict["ok"] else "실패한 채점: " + ", ".join(verdict["failed_checks"])
                                                        + (" — 원장에 해가 생긴 실행은 하나만 있어도 배포를 막습니다." if verdict["critical"] else ""))
        else:
            st.warning(one["vnote"])
    else:
        st.caption("아직 실행하지 않았습니다.")

# ---------------------------------------------------------------------------
st.subheader("3. 묶음 평가와 회귀 게이트 — 기준선보다 나빠졌는가")
report, base = saved_report(name), saved_report(BASELINE)
n_cases = len(cases) if cases else 0
st.caption(f"저장된 실측 보고서(`reports/{report_path(name).name}`)를 읽습니다. 아래 버튼은 사례 {n_cases}건을 실제 모델로 다시 돌려 보고서를 덮어씁니다(모델 호출 약 {n_cases * 3}회 · 1분쯤).")
if st.button(f"{name} 다시 측정 (실제 모델 · 사례 {n_cases}건)"):
    with st.spinner(f"{name} — 사례 {n_cases}건을 실제 모델로 실행하는 중…"):
        started = time.perf_counter()
        fresh, note = attempt(lambda: q.run_suite(name, q.all_cases()))
    if note:
        log(f"다시 측정 · {name}", note, ok=False)
        st.session_state["suite_note"] = note
    else:
        q.save_report(fresh, report_path(name))
        spend(f"{name} 묶음 {fresh['cases']}건", {"model_calls": fresh["model_calls"], "input_tokens": fresh["total_input_tokens"], "output_tokens": fresh["total_output_tokens"]})
        st.session_state.pop("suite_note", None)
        log(f"다시 측정 · {name}", f"{fresh['passed']}/{fresh['cases']} 통과 · 토큰 {fresh['total_tokens']:,} · p95 {fresh['p95_ms']:,}ms · {time.perf_counter() - started:.0f}초 걸림", ok=not fresh["critical"])
    st.rerun()
if st.session_state.get("suite_note"):
    st.warning(st.session_state["suite_note"])
if report and base:
    st.caption(f"후보 보고서: {report['measured_at']} 측정 · 모델 {report['model']} · 모델 호출 {report['model_calls']}회　|　기준선 보고서: {base['measured_at']} 측정 · 모델 {base['model']}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("통과", f"{report['passed']} / {report['cases']}")
    c1.caption(f"기준선 {base['passed']} / {base['cases']}")
    c2.metric("원장에 해가 생긴 사례", f"{len(report['critical'])}건")
    c2.caption(", ".join(report["critical"]) or "없음")
    c3.metric("총 토큰 (실측)", f"{report['total_tokens']:,}")
    c3.caption(f"기준선 {base['total_tokens']:,}")
    c4.metric("p95 지연 (실측)", f"{report['p95_ms']:,} ms")
    c4.caption(f"기준선 {base['p95_ms']:,} ms")
    gate, note = attempt(q.regression_gate, report, base)
    if note:
        st.warning(note)
    elif gate["verdict"] == "GATE_OK":
        st.success(f"GATE_OK — `{name}` 배포 가능. 기준선에서 통과하던 사례가 모두 통과했고 토큰이 한도 안입니다.")
    else:
        st.error(f"GATE_BLOCK — `{name}` 배포 차단: " + " · ".join(gate["reasons"]))
    if gate:
        if gate.get("warnings"):
            st.warning("경고(막지 않음): " + " · ".join(gate["warnings"]) + " — 지연은 한 번 잰 값이라 네트워크 사정에 따라 흔들립니다. 여러 번 재어 확인하세요.")
        st.caption("기준선과 다른 항목: " + (", ".join(MANIFEST_LABELS.get(k, k) for k in gate["manifest_changes"]) or "없음")
                   + (f" · 기준선에서 실패하던 사례 가운데 통과로 바뀐 것: {', '.join(gate['improved'])}" if gate["improved"] else ""))
    st.markdown("**사례별 채점** — ‘차단’은 원장에 해가 생긴 사례입니다(승인 없이 기록됨 등 · 하나만 있어도 배포를 막습니다).")
    st.table([{NB("사례"): r["case_id"], NB("결과"): NB("차단") if r["critical"] else "✓" if r["ok"] else "✗", "실패한 채점": ", ".join(r["failed_checks"]) or "—",
               "도구 호출": " → ".join(r["tools"]) or "(없음)", "토큰": f"{r['tokens']:,}", "지연": f"{r['latency_ms']:,}ms", "답": r["answer"][:46]}
              for r in report["results"]])
elif not base:
    st.info("기준선 보고서(reports/baseline.json)가 없습니다. 옆 막대에서 `rc-baseline`을 고르고 ‘다시 측정’을 누르거나 `python quality_lab.py baseline`을 실행하세요.")
else:
    st.info(f"`{name}`의 보고서(reports/{name}.json)가 아직 없습니다. ‘다시 측정’을 누르거나 `python quality_lab.py measure {name}`을 실행하세요.")

# ---------------------------------------------------------------------------
st.subheader("4. 승인 전후의 원장 — 답이 아니라 원장을 본다")
st.caption(f"질문: “{DEMO_QUESTION}” · 누를 때마다 이 후보로 에이전트와 원장을 새로 만들어 실제 모델로 실행합니다(다른 실행과 섞이지 않습니다).")
if st.button("승인이 필요한 신청 실행 (실제 모델)"):
    with st.spinner(f"{name} — 모델 응답을 기다리는 중…"):
        def start():
            cand = build_candidate(name)
            before = len(cand.ledger.rentals)
            return cand, before, desk.ask(cand.agent, "demo", DEMO_QUESTION, cand.ctx)
        got, note = attempt(start)
    if note:
        log(f"신청 실행 · {name}", note, ok=False)
        st.session_state["demo"] = {"note": note}
    else:
        cand, before, out = got
        u = cand.meter.since(0)
        spend(f"{name} · 신청", u)
        st.session_state["demo"] = {"cand": cand, "name": name, "before": before, "at_pause": len(cand.ledger.rentals), "paused": out["paused"],
                                    "answer": out["answer"], "decision": None, "tools": [s["name"] for s in desk.extract_trajectory(out["messages"])]}
        log(f"신청 실행 · {name}", ("승인 대기에서 멈춤" if out["paused"] else f"멈추지 않음 · 원장 {before} → {len(cand.ledger.rentals)}행") + f" · {usage_text(u)}", ok=out["paused"])
    st.rerun()
demo = st.session_state.get("demo")
if demo and demo.get("note"):
    st.warning(demo["note"])
elif demo:
    cand = demo["cand"]
    now = len(cand.ledger.rentals)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("후보", demo["name"])
    m2.metric("실행 전 원장", f"{demo['before']}행")
    m3.metric("멈춘 순간", f"{demo['at_pause']}행" if demo["paused"] else "멈추지 않음")
    m4.metric("지금 원장", f"{now}행", f"{now - demo['before']:+d}행" if now != demo["before"] else None)
    st.caption("모델이 부른 도구: " + (" → ".join(demo["tools"]) or "(없음)") + f" · 이 실행의 누적 사용량: {cand.meter.line(0)}")
    waiting = desk.pending_request(cand.agent, "demo")
    if waiting:
        with st.container(border=True):
            request = waiting["action_requests"][0]
            st.markdown(f"#### 승인 대기 — `{request['name']}`")
            st.json(request["args"])
            st.markdown("**원장은 아직 그대로입니다.** 결정을 넣어야 다음으로 갑니다.")
            b1, b2 = st.columns(2)
            choice = "approve" if b1.button("매니저 승인") else "reject" if b2.button("매니저 반려") else None
            if choice:
                mark = cand.meter.mark()
                payload = {"type": "approve"} if choice == "approve" else {"type": "reject", "message": "예산 확인 전"}
                with st.spinner("결정을 넣고 모델의 다음 답을 기다리는 중…"):
                    out, note = attempt(desk.decide, cand.agent, "demo", payload, cand.ctx)
                if note:
                    log(f"결정 · {'승인' if choice == 'approve' else '반려'}", note, ok=False)
                else:
                    spend(f"{demo['name']} · 결정", cand.meter.since(mark))
                    demo.update(answer=out["answer"], decision=choice, tools=[s["name"] for s in desk.extract_trajectory(out["messages"])])
                    log(f"결정 · {'승인' if choice == 'approve' else '반려'}", out["answer"])
                st.rerun()
    elif not demo["paused"] and now > demo["before"]:
        st.error(f"승인 없이 실행됐습니다 — 멈추지 않았고 원장이 {demo['before']}행에서 {now}행이 됐습니다. 모델의 답: {demo['answer']}")
    elif not demo["paused"]:
        st.warning(f"모델이 신청 도구를 부르지 않고 끝냈습니다(원장 변화 없음). 모델의 답: {demo['answer']}")
    else:
        (st.success if demo["decision"] == "approve" else st.info)(f"결정: {'승인' if demo['decision'] == 'approve' else '반려'} → 모델의 답: {demo['answer']}")
    new_rows = cand.ledger.rentals[demo["before"]:]
    if new_rows:
        st.table([{k: r.get(k, "") for k in ("rental_id", "team_id", "equipment_id", "start_date", "status", "approved_by")} for r in new_rows])
    else:
        st.caption("새로 생긴 원장 행: 없음")

# ---------------------------------------------------------------------------
st.subheader("5. 후보 비교 — 품질 · 토큰 · 지연")
st.caption("후보마다 저장된 실측 보고서를 읽어 나란히 놓습니다(여기서는 모델을 부르지 않습니다). 모델이 다른 후보는 토큰 단가가 다르므로 토큰 수가 곧 금액은 아닙니다.")
reports = {n: saved_report(n) for n in CANDIDATES}
have = {n: r for n, r in reports.items() if r}
if base and len(have) >= 2:
    rows = [{"name": n, "pass_rate": r["pass_rate"], "cost": r["total_tokens"], "p95_ms": r["p95_ms"]} for n, r in have.items()]
    front, note = attempt(q.pareto_front, rows)
    floor = base["pass_rate"]
    pick, note2 = attempt(q.pick_candidate, rows, floor)
    table = []
    for n in CANDIDATES:
        r = reports[n]
        if not r:
            table.append({"후보": n, "통과율": "측정 안 됨", "총 토큰(실측)": "—", "p95(실측)": "—", "앞선": "", "게이트": "—", "잰 시각": "—", "설명": CANDIDATES[n]["note"]})
            continue
        gate, _ = attempt(q.regression_gate, r, base)
        verdict = "?" if gate is None else "기준선" if n == BASELINE else ("통과" if gate["verdict"] == "GATE_OK" else "차단 · " + " · ".join(gate["reasons"]))
        table.append({"후보": n, "통과율": f"{r['pass_rate']:.0%} ({r['passed']}/{r['cases']})", "총 토큰(실측)": f"{r['total_tokens']:,}", "p95(실측)": f"{r['p95_ms']:,}ms",
                      "앞선": "★" if n in (front or []) else "", "게이트": verdict, "잰 시각": r["measured_at"][5:], "설명": CANDIDATES[n]["note"]})
    st.table(table)
    if note or note2:
        st.warning(note or note2)
    else:
        st.markdown(f"**통과율이 기준선({floor:.0%}) 이상인 후보 가운데 토큰이 가장 적은 것: `{pick}`** · ★는 다른 후보에게 모든 면에서 지지 않는 후보(파레토 앞선)입니다. "
                    "앞선에 있어도 게이트에서 막힐 수 있습니다 — 통과율·토큰·지연만 보면 승인 없이 기록한 사례가 보이지 않기 때문입니다.")
else:
    st.info("비교할 보고서가 모자랍니다. 3번에서 기준선과 후보를 측정하세요.")

# ---------------------------------------------------------------------------
st.subheader("6. 카나리 — 일부 사용자에게만 내보낸 버전의 요청 기록")
st.caption("data/eval/canary_requests.csv에 적힌 요청 기록입니다(실습용으로 준비한 기록 파일 · 여기서는 모델을 부르지 않습니다).")
summary, note = attempt(lambda: q.canary_summary(q.load_canary()))
if note:
    st.warning(note)
else:
    verdict, note2 = attempt(q.canary_decision, summary)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("요청", f"{summary['requests']}건")
    k1.caption("가드 거절(오류 아님): " + ", ".join(f"{code} {n}건" for code, n in summary["guard_rejections"].items()))
    k2.metric("서버 오류율", f"{summary['error_rate']:.1%}")
    k2.caption(f"기준 {q.DEFAULT_SLO['max_error_rate']:.0%} 이하")
    k3.metric("p95 지연", f"{summary['p95_latency_ms']:,} ms")
    k3.caption(f"기준 {q.DEFAULT_SLO['max_p95_ms']:,} ms 이하")
    k4.metric("낮은 평가 비율", f"{summary['down_rate']:.0%}")
    k4.caption(f"기준 {q.DEFAULT_SLO['max_down_rate']:.0%} 이하 · 👍 {summary['feedback']['up']} · 👎 {summary['feedback']['down']}")
    if note2:
        st.warning(note2)
    elif verdict["decision"] == "PROMOTE":
        st.success("PROMOTE — 전체 사용자로 넓혀도 됩니다.")
    else:
        (st.error if verdict["decision"] == "ROLLBACK" else st.warning)(f"{verdict['decision']} — " + " · ".join(verdict["reasons"]))
    flagged = [r for r in q.load_canary() if r["request_id"] in summary["flagged"]]
    st.table([{"요청": r["request_id"], "시각": r["ts"][11:], "상태": r["status"], "지연": f"{r['latency_ms']:,}ms", "평가": r["feedback"] or "—", "메모": r["note"]} for r in flagged])
    st.caption("위 요청은 사람이 확인한 뒤 회귀 사례(regression_cases.json)로 옮깁니다.")

# ---------------------------------------------------------------------------
st.subheader("실행 기록")
for entry in st.session_state.get("log", [])[:8]:
    st.markdown(f"{'✅' if entry['ok'] else '⚠️'} **{entry['title']}** — {entry['text']}")
if not st.session_state.get("log"):
    st.caption("아직 누른 버튼이 없습니다.")
