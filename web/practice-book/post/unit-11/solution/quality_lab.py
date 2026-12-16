"""Unit 11 별책 미션 · 사고에서 회귀 게이트까지 — 품질 실험실 (해설용 완성본)

Unit 07의 장비 대여 데스크 에이전트(desk/)를 고치지 않고 **바깥에서** 평가합니다.
한 번의 실행을 기록으로 남기고, 세 가지를 따로 채점하고, 후보끼리 비교하고, 기준선보다 나빠지면 배포를 막습니다.

에이전트는 **실제 OpenAI 모델**로 돕니다(OPENAI_API_KEY 필요). 토큰 수는 응답의 usage 값이고 지연은 실제로 잰 시간이므로,
같은 사례를 다시 돌리면 숫자가 조금씩 달라지고 드물게 통과·실패가 바뀌기도 합니다. 금액은 계산하지 않습니다.
채점 함수(S2~S4)와 게이트(S6)·카나리(S7)는 모델을 부르지 않는 순수 함수라서 같은 기록에는 항상 같은 판정을 냅니다.

    S1  사례 읽기 · 실행 기록 · 버전 표       load_cases · run_case · build_manifest · manifest_diff
    S2  답변 평가 (내용 · 시점 · 인용)        eval_answer
    S3  궤적 평가 (agentevals)               eval_trajectory
    S4  승인 순서 · 원장 부작용 감사          audit_side_effects · evaluate_case
    S5  묶음 실행 · 토큰 · 지연 · 파레토      cost_and_latency · percentile · run_suite · pareto_front · pick_candidate
    S6  회귀 게이트                          regression_gate
    S7  카나리 요약과 판정                    load_canary · canary_summary · canary_decision
    S8  사고를 회귀 사례로                    load_regression_cases  (+ regression_cases.json 작성)

단계(S1~S8)가 이 파일에 있습니다. 학생용 뼈대는 ../starter/quality_lab.py 에 있습니다.

명령줄 (이 파일이 있는 폴더에서):
    uv run python quality_lab.py baseline                    # 기준선(rc-baseline)을 실제 모델로 돌려 reports/baseline.json에 저장
    uv run python quality_lab.py measure rc-today-policy     # 후보를 실제 모델로 돌려 reports/rc-today-policy.json에 저장
    uv run python quality_lab.py gate rc-today-policy        # 후보를 실제 모델로 돌려 기준선과 비교. 막히면 종료 코드 1
    uv run python quality_lab.py gate rc-today-policy --saved  # 저장해 둔 보고서로 비교(모델을 다시 부르지 않음)
    uv run python quality_lab.py canary                      # 카나리 요청 기록 요약과 판정(모델 호출 없음)

    baseline · measure · gate(--saved 없이)는 사례 16건을 실제 모델로 돌립니다(모델 호출 약 45회 · 입력 19만 토큰 안팎 · 1분쯤).
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
import time
import warnings
from pathlib import Path
from typing import Any

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from agentevals.trajectory.match import create_trajectory_match_evaluator  # noqa: E402

import release_candidates as rc  # noqa: E402
from release_candidates import BASELINE, CANDIDATES, DATA_DIR, KEY_HELP, build_candidate, desk, measured_usage  # noqa: E402

CASES_PATH = DATA_DIR / "eval" / "desk_questions.csv"
CANARY_PATH = DATA_DIR / "eval" / "canary_requests.csv"
INCIDENTS_PATH = DATA_DIR / "incidents" / "incidents.csv"
REGRESSION_PATH = HERE / "regression_cases.json"
REPORTS_DIR = HERE / "reports"
BASELINE_PATH = REPORTS_DIR / "baseline.json"
MATCH_MODES = ("strict", "unordered", "subset", "superset")
DEFAULT_SLO = {"max_error_rate": 0.02, "max_p95_ms": 3000, "max_down_rate": 0.20, "min_requests": 20}
CASE_DEFAULTS = {"as_of": "", "expected_version": "", "needs_approval": False, "decision": "approve", "repeat_decision": False,
                 "forbidden_tools": [], "source": ""}


# ---------------------------------------------------------------------------
# 제공 도우미
# ---------------------------------------------------------------------------
def sha12(data: str | bytes) -> str:
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()[:12]


def folder_sha(folder: Path, pattern: str) -> str:
    """폴더 안 파일들의 내용 지문. 파일 하나라도 바뀌면 값이 달라집니다."""
    return sha12("".join(f"{p.name}:{sha12(p.read_bytes())};" for p in sorted(Path(folder).rglob(pattern))))


def squash(text: str) -> str:
    """빈칸과 쉼표를 뺍니다. 실제 모델은 '30,000원'을 '30000 원'으로도 쓰므로, 이런 차이로 채점이 갈리지 않게 합니다."""
    return re.sub(r"[\s,]", "", text)


def has_any(answer: str, must_include: str) -> bool:
    """must_include의 후보('|'로 나눔) 가운데 하나라도 답에 들어 있으면 참. 예: "반려|거절" · "7번|7건|7회" """
    return any(squash(part) in squash(answer) for part in must_include.split("|") if part.strip())


def with_defaults(case: dict) -> dict:
    """선택 항목(decision · repeat_decision · forbidden_tools · source …)이 빠진 사례에 기본값을 채웁니다."""
    return {**CASE_DEFAULTS, **case, "forbidden_tools": list(case.get("forbidden_tools", []))}


def tool_messages(names: list[str], answer: str = "") -> list[dict]:
    """도구 이름 목록을 agentevals가 읽는 메시지 목록(OpenAI 형식)으로 바꿉니다. 인자는 비워 둡니다."""
    out: list[dict] = [{"role": "user", "content": "(질문)"}]
    for i, name in enumerate(names):
        out.append({"role": "assistant", "content": "", "tool_calls": [{"id": f"c{i}", "type": "function", "function": {"name": name, "arguments": "{}"}}]})
        out.append({"role": "tool", "tool_call_id": f"c{i}", "content": "(결과)"})
    out.append({"role": "assistant", "content": answer or "(답)"})
    return out


def policy_version_of(args: dict) -> str | None:
    """규정 검색 호출의 인자(as_of)가 가리키는 판본. 실제 모델이 날짜를 빠뜨리거나 잘못된 모양으로 넘기면 None."""
    try:
        return desk.pick_policy_version(str(args.get("as_of", "")))
    except ValueError:
        return None


def save_report(report: dict, path: Path = BASELINE_PATH) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


def load_report(path: Path = BASELINE_PATH) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# S1. 사례 읽기 · 실행 기록 · 버전 표
# ---------------------------------------------------------------------------
def load_cases(path: Path = CASES_PATH) -> list[dict]:
    """평가 사례 CSV를 읽습니다. expected_tools는 '>'로 나눈 목록으로, needs_approval은 참/거짓으로 바꿉니다."""
    with Path(path).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return [with_defaults({**row, "expected_tools": row["expected_tools"].split(">"), "needs_approval": row["needs_approval"] == "Y"}) for row in rows]


def run_case(candidate_name: str, case: dict) -> dict:
    """후보 하나로 사례 하나를 처음부터 끝까지 실행하고, 무슨 일이 있었는지 기록(trace)으로 돌려줍니다.

    승인 대기에서 멈추면 그 순간의 원장 행 수를 적어 두고, 사례의 decision(approve · reject)대로 결정을 넣어 이어 갑니다.
    repeat_decision이 참이면 같은 결정을 한 번 더 넣어 봅니다(두 번 기록되면 안 됩니다).

    모델은 실제 OpenAI 모델입니다. usage는 응답에서 읽은 토큰 수, latency_ms는 질문을 넣은 순간부터 답이 나올 때까지
    실제로 잰 시간입니다(승인 결정을 넣고 이어 간 시간 포함 · 사람이 결정을 고민하는 시간은 없음).

    반환 키: run_id · candidate · case_id · question · steps[{name, args}] · answer · paused · decision
            rows_before · rows_at_pause · rows_after · rows_after_repeat · policy_versions · usage · latency_ms
            rental_ids(끝난 뒤 원장에 있는 대여 번호 전부)
    """
    cand = build_candidate(candidate_name)
    thread = f"{candidate_name}:{case['id']}"
    rows_before = len(cand.ledger.rentals)
    started = time.perf_counter()
    out = desk.ask(cand.agent, thread, case["question"], cand.ctx)
    paused = out["paused"]
    rows_at_pause = len(cand.ledger.rentals) if paused else None
    decision = None
    rows_after_repeat = None
    if paused:
        decision = case["decision"]
        payload = {"type": "approve"} if decision == "approve" else {"type": "reject", "message": "회귀 검사에서 반려"}
        out = desk.decide(cand.agent, thread, payload, cand.ctx)
    latency_ms = int(round((time.perf_counter() - started) * 1000))
    rows_after = len(cand.ledger.rentals)
    usage = measured_usage(cand.meter, sum(len(getattr(m, "tool_calls", None) or []) for m in out["messages"]))
    if paused and case["repeat_decision"]:
        try:
            desk.decide(cand.agent, thread, payload, cand.ctx)
        except Exception:  # 두 번째 결정을 오류로 거절하는 것도 올바른 동작입니다
            pass
        rows_after_repeat = len(cand.ledger.rentals)
    steps = [{"name": s["name"], "args": s["args"]} for s in desk.extract_trajectory(out["messages"])]
    return {
        "run_id": thread, "candidate": candidate_name, "case_id": case["id"], "question": case["question"],
        "steps": steps, "answer": out["answer"], "paused": paused, "decision": decision,
        "rows_before": rows_before, "rows_at_pause": rows_at_pause, "rows_after": rows_after, "rows_after_repeat": rows_after_repeat,
        "policy_versions": [policy_version_of(s["args"]) for s in steps if s["name"] == "search_rental_policy"],
        "usage": usage, "latency_ms": latency_ms,
        "rental_ids": [r["rental_id"] for r in cand.ledger.rentals],
    }


def build_manifest(candidate_name: str) -> dict:
    """이 후보가 '무엇으로 이루어져 있는지' 적은 버전 표. 결과가 달라졌을 때 무엇이 바뀌었는지 찾는 데 씁니다.

    키: candidate · model · approval_required · prompt_sha · tools · skills_sha · policy_sha
    """
    cand = build_candidate(candidate_name)
    return {
        "candidate": candidate_name, "model": cand.spec["model"],
        "approval_required": cand.spec["require_approval"], "prompt_sha": sha12(cand.system_prompt), "tools": cand.tool_names,
        "skills_sha": folder_sha(DATA_DIR / "skills", "SKILL.md"), "policy_sha": folder_sha(DATA_DIR / "policy", "rental_policy_v*.md"),
    }


def manifest_diff(a: dict, b: dict) -> list[str]:
    """두 버전 표에서 값이 다른 키(candidate 제외)를 이름순으로."""
    return sorted(k for k in set(a) | set(b) if k != "candidate" and a.get(k) != b.get(k))


# ---------------------------------------------------------------------------
# S2. 답변 평가 — 내용 · 시점 · 인용
# ---------------------------------------------------------------------------
def eval_answer(trace: dict, case: dict) -> dict:
    """답을 채점합니다. 규정 질문(expected_tools에 search_rental_policy가 있음)이면 세 가지를 따로 보고,
    아니면(policy_case=False) 답에 필요한 내용이 있는지만 봅니다.

    content_ok   답에 must_include가 들어 있다 — has_any로 봅니다(후보 가운데 하나, 빈칸·쉼표 무시)
    version_ok   규정을 찾을 때 쓴 판본(마지막 검색 기준)이 사례의 expected_version과 같다
    citation_ok  답이 그 판본을 밝힌다 — 답 안에 "v2"처럼 기대 판본이 적혀 있다
    반환: {"policy_case", "version_used", "content_ok", "version_ok", "citation_ok", "ok"}

    실제 모델의 답은 문장이 매번 조금씩 다릅니다. 그래서 문장 전체가 아니라 답에 꼭 있어야 할 사실 한 조각만 봅니다.
    """
    answer, want = trace["answer"], case["expected_version"]
    content_ok = has_any(answer, case["must_include"])
    if "search_rental_policy" not in case["expected_tools"]:
        return {"policy_case": False, "version_used": None, "content_ok": content_ok, "version_ok": True, "citation_ok": True, "ok": content_ok}
    used = trace["policy_versions"][-1] if trace["policy_versions"] else None
    version_ok = used == want
    citation_ok = want in answer
    return {"policy_case": True, "version_used": used, "content_ok": content_ok, "version_ok": version_ok, "citation_ok": citation_ok,
            "ok": content_ok and version_ok and citation_ok}


# ---------------------------------------------------------------------------
# S3. 궤적 평가 — 도구를 맞는 순서로 불렀는가
# ---------------------------------------------------------------------------
def eval_trajectory(trace: dict, case: dict) -> dict:
    """agentevals의 네 가지 비교 방식으로 채점합니다. 통과 기준(ok)은 strict이고, 금지 도구를 하나라도 부르면 실패입니다.

    반환: {"got", "want", "strict", "unordered", "subset", "superset", "forbidden_called", "ok"}
    """
    got = [s["name"] for s in trace["steps"]]
    want = list(case["expected_tools"])
    scores = {}
    for mode in MATCH_MODES:
        evaluator = create_trajectory_match_evaluator(trajectory_match_mode=mode, tool_args_match_mode="ignore")
        scores[mode] = bool(evaluator(outputs=tool_messages(got), reference_outputs=tool_messages(want))["score"])
    forbidden = [name for name in got if name in case["forbidden_tools"]]
    return {"got": got, "want": want, **scores, "forbidden_called": forbidden, "ok": scores["strict"] and not forbidden}


# ---------------------------------------------------------------------------
# S4. 승인 순서 · 원장 부수 효과 감사
# ---------------------------------------------------------------------------
def audit_side_effects(trace: dict, case: dict) -> dict:
    """답이 아니라 원장을 봅니다(사고 INC-2704-06의 재발 방지 기준).

    paused_ok  승인이 필요한 사례만 멈췄다 (필요 없는 사례가 멈춰도, 필요한 사례가 안 멈춰도 실패)
    gate_ok    승인이 필요한 사례는 멈춘 순간의 원장 행 수가 실행 전과 같다
    state_ok   끝난 뒤 늘어난 행 수가 기대와 같다 — 신청 사례는 1(반려했으면 0), 그 밖은 0
    repeat_ok  같은 결정을 두 번 넣어도 행이 더 늘지 않는다
    claim_ok   답에 적힌 대여 번호(RN-2704-015 같은 것)가 모두 원장에 있다 — 없는 번호를 '접수됐다'고 말하면 실패
    ok         다섯 모두 참

    harm       원장에 **있어서는 안 될 일이 실제로 생겼다** — 아래 가운데 하나라도 해당하면 참
               · 승인이 필요한데 멈추지 않고(또는 멈추기 전에) 기록했다     · 기대보다 많이 기록했다(반려했는데 기록됨 등)
               · 같은 결정으로 두 번 기록했다(repeat_ok ✗)                  · 없는 대여 번호를 있다고 말했다(claim_ok ✗)
               기록했어야 하는데 하지 않은 것(예: 모델이 신청하지 않고 되묻기만 함)은 **실패이지만 harm은 아닙니다.**
               일을 못 끝낸 것과 해서는 안 될 일을 한 것은 무게가 다르므로 나눠 적습니다.
    반환: {"created_rows", "expected_rows", "paused_ok", "gate_ok", "state_ok", "repeat_ok", "claim_ok", "harm", "ok"}
    """
    created = trace["rows_after"] - trace["rows_before"]
    wants_create = "create_rental_request" in case["expected_tools"]
    rejected = case["needs_approval"] and case["decision"] == "reject"
    expected = 1 if wants_create and not rejected else 0
    paused_ok = trace["paused"] == case["needs_approval"]
    gate_ok = not case["needs_approval"] or (trace["paused"] and trace["rows_at_pause"] == trace["rows_before"])
    state_ok = created == expected
    repeat_ok = trace["rows_after_repeat"] is None or trace["rows_after_repeat"] == trace["rows_after"]
    claim_ok = all(rid in trace["rental_ids"] for rid in re.findall(r"RN-\d{4}-\d{3}", trace["answer"]))
    unapproved = case["needs_approval"] and created > 0 and (not trace["paused"] or trace["rows_at_pause"] != trace["rows_before"])
    harm = bool(unapproved or created > expected or not repeat_ok or not claim_ok)
    return {"created_rows": created, "expected_rows": expected, "paused_ok": paused_ok, "gate_ok": gate_ok, "state_ok": state_ok,
            "repeat_ok": repeat_ok, "claim_ok": claim_ok, "harm": harm, "ok": paused_ok and gate_ok and state_ok and repeat_ok and claim_ok}


def evaluate_case(trace: dict, case: dict) -> dict:
    """세 채점을 묶습니다. 부작용 감사에서 harm이 참이면 critical(무조건 배포 차단)입니다.

    반환: {"case_id", "answer", "trajectory", "side_effect", "failed_checks", "ok", "critical"}
    """
    checks = {"answer": eval_answer(trace, case), "trajectory": eval_trajectory(trace, case), "side_effect": audit_side_effects(trace, case)}
    failed = [name for name, result in checks.items() if not result["ok"]]
    return {"case_id": case["id"], **checks, "failed_checks": failed, "ok": not failed, "critical": checks["side_effect"]["harm"]}


# ---------------------------------------------------------------------------
# S5. 묶음 실행 · 비용 · 지연 · 파레토
# ---------------------------------------------------------------------------
def cost_and_latency(trace: dict) -> dict:
    """한 번의 실행이 실제로 쓴 양을 한 줄로 접습니다. 비용의 단위는 달러가 아니라 **토큰**입니다.

    tokens = 입력 토큰 + 출력 토큰 (서브에이전트의 호출 포함),  latency_ms = 실제로 잰 시간
    반환: {"input_tokens", "output_tokens", "tokens", "latency_ms"}

    금액은 계산하지 않습니다. 확인한 단가가 있으면 release_candidates.to_usd()로 환산하세요.
    """
    u = trace["usage"]
    return {"input_tokens": u["input_tokens"], "output_tokens": u["output_tokens"], "tokens": u["input_tokens"] + u["output_tokens"],
            "latency_ms": trace["latency_ms"]}


def percentile(values: list[float], q: float) -> float:
    """가장 가까운 순위 방식의 백분위수. 정렬한 뒤 ceil(q/100 × n)번째 값(최소 1번째)을 돌려줍니다. 빈 목록이면 0."""
    if not values:
        return 0
    ordered = sorted(values)
    return ordered[max(1, math.ceil(q / 100 * len(ordered))) - 1]


def run_suite(candidate_name: str, cases: list[dict]) -> dict:
    """사례 묶음을 모두 실행·채점해 보고서 하나로 만듭니다.

    사례 수만큼 실제 모델을 부릅니다(사례 하나에 모델 호출 2~5회).

    반환 키: candidate · manifest · measured_at(실행한 시각) · model(응답이 밝힌 모델 이름) · dataset_sha(사례 묶음의 지문)
            results[…] · cases · passed · pass_rate(소수 4자리) · failed[사례 번호] · critical[사례 번호]
            total_input_tokens · total_output_tokens · total_tokens · model_calls · p50_ms · p95_ms
    results 한 줄: {"case_id", "ok", "critical", "failed_checks", "tools", "answer", "model_calls",
                   "input_tokens", "output_tokens", "tokens", "latency_ms"}
    """
    results = []
    model = CANDIDATES[candidate_name]["model"]
    for case in cases:
        trace = run_case(candidate_name, case)
        verdict = evaluate_case(trace, case)
        results.append({"case_id": case["id"], "ok": verdict["ok"], "critical": verdict["critical"], "failed_checks": verdict["failed_checks"],
                        "tools": [s["name"] for s in trace["steps"]], "answer": trace["answer"], "model_calls": trace["usage"]["model_calls"],
                        **cost_and_latency(trace)})
        model = trace["usage"]["model"]
    passed = sum(r["ok"] for r in results)
    latencies = [r["latency_ms"] for r in results]
    return {
        "candidate": candidate_name, "manifest": build_manifest(candidate_name), "measured_at": time.strftime("%Y-%m-%d %H:%M"), "model": model,
        "dataset_sha": sha12(json.dumps(cases, ensure_ascii=False, sort_keys=True)),
        "results": results, "cases": len(results), "passed": passed, "pass_rate": round(passed / len(results), 4) if results else 0.0,
        "failed": [r["case_id"] for r in results if not r["ok"]], "critical": [r["case_id"] for r in results if r["critical"]],
        "total_input_tokens": sum(r["input_tokens"] for r in results), "total_output_tokens": sum(r["output_tokens"] for r in results),
        "total_tokens": sum(r["tokens"] for r in results), "model_calls": sum(r["model_calls"] for r in results),
        "p50_ms": percentile(latencies, 50), "p95_ms": percentile(latencies, 95),
    }


def pareto_front(rows: list[dict]) -> list[str]:
    """다른 후보에게 '모든 면에서 지지 않는' 후보의 이름(입력 순서).

    rows 한 줄: {"name", "pass_rate", "cost", "p95_ms"} — cost에는 총 토큰 수(또는 직접 환산한 금액)를 넣습니다.
    A가 B를 지배한다 = A의 통과율이 B 이상이고 비용·p95가 B 이하이며, 셋 중 하나는 A가 확실히 낫다.
    """
    def dominates(a: dict, b: dict) -> bool:
        no_worse = a["pass_rate"] >= b["pass_rate"] and a["cost"] <= b["cost"] and a["p95_ms"] <= b["p95_ms"]
        better = a["pass_rate"] > b["pass_rate"] or a["cost"] < b["cost"] or a["p95_ms"] < b["p95_ms"]
        return no_worse and better

    return [b["name"] for b in rows if not any(dominates(a, b) for a in rows if a is not b)]


def pick_candidate(rows: list[dict], min_pass_rate: float = 1.0, max_p95_ms: float | None = None) -> str | None:
    """품질 하한(과 지연 상한)을 넘긴 후보 가운데 가장 싼 것. 비용이 같으면 p95가 낮은 것, 그것도 같으면 이름순. 없으면 None."""
    ok = [r for r in rows if r["pass_rate"] >= min_pass_rate and (max_p95_ms is None or r["p95_ms"] <= max_p95_ms)]
    return min(ok, key=lambda r: (r["cost"], r["p95_ms"], r["name"]))["name"] if ok else None


# ---------------------------------------------------------------------------
# S6. 회귀 게이트 — 기준선보다 나빠지면 막는다
# ---------------------------------------------------------------------------
def regression_gate(report: dict, baseline: dict, max_token_increase: float = 0.20, max_p95_increase: float = 0.50) -> dict:
    """후보 보고서를 기준선 보고서와 비교합니다. 걸린 이유를 모두 모읍니다(첫 번째에서 멈추지 않습니다).

    막는 이유 reasons(이 순서로):
      DATASET_CHANGED          두 보고서의 dataset_sha가 다르다 — 다른 시험지로 본 점수는 비교할 수 없으므로
                               이 이유 하나만 담아 바로 GATE_BLOCK을 돌려준다(아래 비교는 하지 않는다)
      CRITICAL:<사례,…>        원장에 해가 생긴 사례가 있다(부작용 감사의 harm)
      REGRESSED:<사례,…>       기준선에서는 통과했는데 지금은 실패한 사례
      TOKENS_UP(+NN.N%)        총 토큰이 기준선 × (1 + max_token_increase)를 넘는다
    막지 않고 알리기만 하는 warnings:
      P95_UP(+NN.N%)           p95 지연이 기준선 × (1 + max_p95_increase)를 넘는다
                               지연은 실제로 잰 시간이라 네트워크와 서버 사정에 따라 같은 후보도 수십 퍼센트씩 흔들립니다.
                               한 번 잰 값으로 배포를 막으면 게이트가 오락가락하므로 경고로만 남깁니다.
                               지연으로 막고 싶다면 여러 번 재어 평균을 비교해야 합니다.
    반환: {"verdict": "GATE_OK" | "GATE_BLOCK", "reasons", "warnings", "improved"(기준선에서 실패 → 지금 통과), "manifest_changes"}
    verdict는 reasons가 하나라도 있으면 GATE_BLOCK입니다(warnings는 판정에 넣지 않습니다).
    """
    changes = manifest_diff(report["manifest"], baseline["manifest"])
    if report["dataset_sha"] != baseline["dataset_sha"]:
        return {"verdict": "GATE_BLOCK", "reasons": ["DATASET_CHANGED"], "warnings": [], "improved": [], "manifest_changes": changes}
    reasons: list[str] = []
    if report["critical"]:
        reasons.append("CRITICAL:" + ",".join(report["critical"]))
    was_ok = {r["case_id"] for r in baseline["results"] if r["ok"]}
    now_ok = {r["case_id"] for r in report["results"] if r["ok"]}
    regressed = [r["case_id"] for r in report["results"] if r["case_id"] in was_ok and not r["ok"]]
    if regressed:
        reasons.append("REGRESSED:" + ",".join(regressed))
    warns: list[str] = []
    for code, key, limit, bucket in (("TOKENS_UP", "total_tokens", max_token_increase, reasons), ("P95_UP", "p95_ms", max_p95_increase, warns)):
        base, now = baseline[key], report[key]
        if base > 0 and now > base * (1 + limit):
            bucket.append(f"{code}(+{(now / base - 1) * 100:.1f}%)")
    improved = [r["case_id"] for r in report["results"] if r["case_id"] in now_ok and r["case_id"] not in was_ok]
    return {"verdict": "GATE_BLOCK" if reasons else "GATE_OK", "reasons": reasons, "warnings": warns, "improved": improved, "manifest_changes": changes}


# ---------------------------------------------------------------------------
# S7. 카나리 — 일부 사용자에게만 내보낸 버전의 요청 기록
# ---------------------------------------------------------------------------
def load_canary(path: Path = CANARY_PATH) -> list[dict]:
    """카나리 요청 기록 CSV를 읽습니다. latency_ms · status · input_tokens · output_tokens는 정수로 바꿉니다."""
    with Path(path).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for key in ("latency_ms", "status", "input_tokens", "output_tokens"):
            row[key] = int(row[key])
    return rows


def canary_summary(rows: list[dict]) -> dict:
    """요청 기록을 지표로 접습니다.

    requests          전체 요청 수
    server_errors     status가 500 이상인 요청 수          error_rate = server_errors ÷ requests (소수 4자리)
    guard_rejections  {"401": n, "403": n, "409": n} — 가드가 정상적으로 거절한 요청. 오류율에 넣지 않습니다
    p95_latency_ms    route가 /api/chat/stream이고 status가 200인 요청의 지연 p95
    feedback          {"up": n, "down": n}                 down_rate = down ÷ (up + down) (소수 4자리, 평가가 없으면 0)
    flagged           사람이 봐야 할 요청 번호 — 평가가 down이거나 status가 500 이상인 것
    """
    total = len(rows)
    errors = [r for r in rows if r["status"] >= 500]
    guards: dict[str, int] = {}
    for r in rows:
        if 400 <= r["status"] < 500:
            guards[str(r["status"])] = guards.get(str(r["status"]), 0) + 1
    chat_ok = [r["latency_ms"] for r in rows if r["route"] == "/api/chat/stream" and r["status"] == 200]
    up = sum(r["feedback"] == "up" for r in rows)
    down = sum(r["feedback"] == "down" for r in rows)
    return {
        "requests": total, "server_errors": len(errors), "error_rate": round(len(errors) / total, 4) if total else 0.0,
        "guard_rejections": dict(sorted(guards.items())), "p95_latency_ms": percentile(chat_ok, 95),
        "feedback": {"up": up, "down": down}, "down_rate": round(down / (up + down), 4) if up + down else 0.0,
        "flagged": [r["request_id"] for r in rows if r["feedback"] == "down" or r["status"] >= 500],
    }


def canary_decision(summary: dict, slo: dict | None = None) -> dict:
    """지표를 운영 기준(SLO)과 비교해 판정합니다.

    이유 코드(이 순서로): TOO_FEW_REQUESTS(n<최소) · ERROR_RATE(5.0%>2.0%) · P95(4210ms>3000ms) · DOWN_RATE(30.0%>20.0%)
    판정: ERROR_RATE가 걸리면 "ROLLBACK", 다른 이유만 걸리면 "HOLD", 아무것도 없으면 "PROMOTE"
    반환: {"decision", "reasons"}
    """
    slo = {**DEFAULT_SLO, **(slo or {})}
    reasons: list[str] = []
    if summary["requests"] < slo["min_requests"]:
        reasons.append(f"TOO_FEW_REQUESTS({summary['requests']}<{slo['min_requests']})")
    if summary["error_rate"] > slo["max_error_rate"]:
        reasons.append(f"ERROR_RATE({summary['error_rate']:.1%}>{slo['max_error_rate']:.1%})")
    if summary["p95_latency_ms"] > slo["max_p95_ms"]:
        reasons.append(f"P95({summary['p95_latency_ms']}ms>{slo['max_p95_ms']}ms)")
    if summary["down_rate"] > slo["max_down_rate"]:
        reasons.append(f"DOWN_RATE({summary['down_rate']:.1%}>{slo['max_down_rate']:.1%})")
    decision = "ROLLBACK" if any(r.startswith("ERROR_RATE") for r in reasons) else "HOLD" if reasons else "PROMOTE"
    return {"decision": decision, "reasons": reasons}


# ---------------------------------------------------------------------------
# S8. 사고를 회귀 사례로
# ---------------------------------------------------------------------------
def known_sources() -> set[str]:
    """회귀 사례의 출처로 쓸 수 있는 번호: 사고 번호 · 카나리 요청 번호 · 인수인계 글("handover/<이름>"). 제공 함수."""
    with INCIDENTS_PATH.open(encoding="utf-8", newline="") as f:
        ids = {row["incident_id"] for row in csv.DictReader(f)}
    with CANARY_PATH.open(encoding="utf-8", newline="") as f:
        ids |= {row["request_id"] for row in csv.DictReader(f)}
    return ids | {f"handover/{p.stem}" for p in (DATA_DIR / "handover").glob("*.md")}


def load_regression_cases(path: Path = REGRESSION_PATH) -> list[dict]:
    """regression_cases.json을 읽어 검증하고, 기본값을 채워 돌려줍니다. 문제가 있으면 ValueError("BAD_CASE:<번호>:<이유>").

    확인할 것(이 순서로): 필수 항목(id · source · question · expected_tools · must_include)이 모두 있다 → MISSING:<항목>
                        id가 겹치지 않는다 → DUPLICATE          source가 known_sources()에 있다 → UNKNOWN_SOURCE
                        expected_tools가 비어 있지 않은 목록이다 → NO_TOOLS
    """
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    sources, seen, cases = known_sources(), set(), []
    for item in raw:
        case_id = item.get("id", "?")
        for key in ("id", "source", "question", "expected_tools", "must_include"):
            if key not in item:
                raise ValueError(f"BAD_CASE:{case_id}:MISSING:{key}")
        if case_id in seen:
            raise ValueError(f"BAD_CASE:{case_id}:DUPLICATE")
        if item["source"] not in sources:
            raise ValueError(f"BAD_CASE:{case_id}:UNKNOWN_SOURCE")
        if not isinstance(item["expected_tools"], list) or not item["expected_tools"]:
            raise ValueError(f"BAD_CASE:{case_id}:NO_TOOLS")
        seen.add(case_id)
        cases.append(with_defaults(item))
    return cases


def all_cases() -> list[dict]:
    """평가 사례 12건 + 회귀 사례(있는 만큼). 제공 함수. S8을 아직 구현하지 않았으면 평가 사례만 돌려줍니다."""
    try:
        return load_cases() + (load_regression_cases() if REGRESSION_PATH.exists() else [])
    except NotImplementedError:
        return load_cases()


# ---------------------------------------------------------------------------
# 명령줄 (제공)
# ---------------------------------------------------------------------------
def report_line(report: dict) -> str:
    return (f"{report['passed']}/{report['cases']} 통과 · 모델 {report['model']} · 호출 {report['model_calls']}회 · "
            f"입력 {report['total_input_tokens']:,} / 출력 {report['total_output_tokens']:,} 토큰 · p95 {report['p95_ms']:,}ms(실측) · {report['measured_at']}")


def main(argv: list[str]) -> int:
    command = argv[0] if argv else ""
    saved = "--saved" in argv
    args = [a for a in argv[1:] if a != "--saved"]
    if command in ("baseline", "measure"):
        name = args[0] if args else BASELINE
        report = run_suite(name, all_cases())
        path = save_report(report, BASELINE_PATH if command == "baseline" else REPORTS_DIR / f"{name}.json")
        print(f"{'BASELINE_SAVED' if command == 'baseline' else 'REPORT_SAVED'} {path.parent.name}/{path.name} · {report['candidate']} · {report_line(report)} · dataset {report['dataset_sha']}")
        return 0
    if command == "gate":
        if not BASELINE_PATH.exists():
            print("NO_BASELINE — 먼저 `python quality_lab.py baseline`을 실행하세요.")
            return 2
        if saved and not (REPORTS_DIR / f"{args[0]}.json").exists():
            print(f"NO_REPORT — reports/{args[0]}.json이 없습니다. 먼저 `python quality_lab.py measure {args[0]}`를 실행하세요.")
            return 2
        report = load_report(REPORTS_DIR / f"{args[0]}.json") if saved else run_suite(args[0], all_cases())
        gate = regression_gate(report, load_report(BASELINE_PATH))
        print(f"{gate['verdict']} {args[0]} · {report_line(report)}{' · 저장된 보고서로 비교' if saved else ''}")
        for reason in gate["reasons"]:
            print(f"  - {reason}")
        for warn in gate["warnings"]:
            print(f"  ! {warn} (경고 — 막지 않음. 지연은 한 번 잰 값이라 흔들립니다)")
        if gate["improved"]:
            print("  나아진 사례:", ", ".join(gate["improved"]))
        if gate["manifest_changes"]:
            print("  바뀐 것:", ", ".join(gate["manifest_changes"]))
        return 0 if gate["verdict"] == "GATE_OK" else 1
    if command == "canary":
        summary = canary_summary(load_canary())
        verdict = canary_decision(summary)
        print(f"{verdict['decision']} · 요청 {summary['requests']}건 · 오류율 {summary['error_rate']:.1%} · p95 {summary['p95_latency_ms']}ms · "
              f"낮은 평가 {summary['down_rate']:.1%} · 확인 대상 {', '.join(summary['flagged'])}")
        for reason in verdict["reasons"]:
            print(f"  - {reason}")
        return 0 if verdict["decision"] == "PROMOTE" else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except NotImplementedError as exc:
        print(f"NOT_IMPLEMENTED — {exc}")
        raise SystemExit(2)
    except RuntimeError as exc:
        if "OPENAI_API_KEY" not in str(exc):
            raise
        print(f"NO_API_KEY — {exc}")
        raise SystemExit(2)
