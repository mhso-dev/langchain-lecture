"""Unit 04 워크플로 패턴 공용 모듈(workflow_lab): 04-01~04-11과 ``apps/unit-04``가 함께 쓰는 정본(canonical) 정의입니다.

강의마다 스키마 이름을 바꿔 다시 선언하던 코드(``NoticeRequirements`` ↔ ``ExtractedRequirements`` ↔ ``NoticeSpec``,
``EvaluationResult`` ↔ ``EvalVerdict``, 사용량 헬퍼 4종, 토큰 경계 검사 3종)를 **한 가지 이름**으로 통일했습니다.

    from langchain_lecture.workflow_lab import NoticeRequirements, step1_extract, contains_exact_token, clamp_plan
    from langchain_lecture.workflow_lab import EvaluationResult, generate_draft, evaluate_draft, with_usage

OpenAI 클라이언트는 함수를 처음 호출할 때 만들어집니다(``client=`` 인자로 직접 넘겨도 됩니다).
"""

from __future__ import annotations

import contextvars
import functools
import re
import time
from typing import Any, Callable, Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field

from langchain_lecture.nb_helpers import extract_usage

__all__ = [
    "MODEL",
    "REASONING_NONE",
    "MAX_WORKERS",
    "get_client",
    "NoticeRequirements",
    "StepRecord",
    "EvaluationResult",
    "SubTask",
    "OrchestratorPlan",
    "extract_usage",
    "usage_tuple",
    "contains_exact_token",
    "check_keywords",
    "check_policy_signals",
    "find_first_missing_step",
    "step1_extract",
    "priority_badge",
    "clamp_plan",
    "hard_check_draft",
    "evaluate_draft",
    "generate_draft",
    "with_usage",
    "enforce_hard_rules",
    "validate_constraints",
]

MODEL = "gpt-6-luna"
"""Unit 04 전 강의 공통 실습 모델."""

REASONING_NONE = {"effort": "none"}
"""``gpt-6-luna``는 기본 추론 강도가 ``medium``이라 ``temperature``만 넘기면 400 오류가 납니다. 추론을 끄고(``none``) ``temperature``와 함께 씁니다."""

MAX_WORKERS = 4
"""오케스트레이터 워커 폭주를 막는 하드 상한(04-07 · 04-08)."""

_CLIENT: Any = None


def get_client() -> Any:
    """``OpenAI()`` 클라이언트를 처음 한 번만 만들어 재사용합니다(미리 로드된 OS 환경변수 OPENAI_API_KEY 사용)."""
    global _CLIENT
    if _CLIENT is None:
        from openai import OpenAI

        _CLIENT = OpenAI()
    return _CLIENT


# ---------------------------------------------------------------------------
# 1. 정본 스키마
# ---------------------------------------------------------------------------


class NoticeRequirements(BaseModel):
    """1단계 추출기가 모임 메모에서 뽑아야 할 공지 요구사항(04-01 정본 이름 · 04-02/04-11도 이 이름 사용)."""

    event_name: str = Field(description="모임/행사명 (예: 서울숲 SPRING 피크닉)")
    target_members: str = Field(description="안내 대상 회원")
    fee_krw: str = Field(description="1인 참가비 금액 표기 (예: 25,000원)")
    rain_plan: str = Field(description="우천 시 대안 계획 (예: 우천 시 야외 피크닉 취소 후 실내 볼링장 전환)")
    promo_code: str = Field(description="할인 프로모션 코드 (예: SPRING10)")
    required_tokens: List[str] = Field(description="원문 그대로 유지할 할인코드·전화번호·금액 (예: SPRING10, 02-555-0199, 25,000원)")
    max_bullets: int = Field(description="허용되는 최대 불릿 개수")
    max_chars: int = Field(description="공백 포함 최대 글자 수")
    forbidden_phrases: List[str] = Field(description="절대 사용하면 안 되는 금지 표현")


class StepRecord(BaseModel):
    """워크플로 단계 1개의 입력·출력·지연·토큰·점검 신호 기록(04-11 노트북과 앱이 같은 모델을 씀)."""

    step_no: int
    step_name: str
    status: str = "ok"  # "ok" | "warn" | "fail"
    input_preview: str = ""
    output_text: str = ""
    duration_ms: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    keyword_hits: Dict[str, bool] = Field(default_factory=dict)
    policy_warnings: List[str] = Field(default_factory=list)
    meta: Dict[str, str] = Field(default_factory=dict)


class EvaluationResult(BaseModel):
    """평가자(Evaluator)가 루프 지속 여부와 구체적 퇴고 지시를 돌려주는 채점표(04-09 정본 · 04-10도 그대로 사용)."""

    passed: bool = Field(description="모든 필수 규칙을 충족하고 85점 이상이면 True, 하나라도 미달이면 False")
    score: int = Field(ge=0, le=100, description="루브릭 종합 점수 (0~100)")
    missing_items: List[str] = Field(default_factory=list, description="누락되거나 위반된 기준 목록")
    specific_feedback: str = Field(description="생성자가 다음 수정에서 바로 반영할 구체적 수정 지시")


class SubTask(BaseModel):
    """오케스트레이터가 워커 1명에게 배정하는 독립 하위 과제(04-07 · 04-08)."""

    task_id: str = Field(description="작업 ID (예: T1, T2, T3, T4)")
    role: str = Field(description="담당 여행 전문가 역할 (예: 숙소·교통 플래너, 효도 맛집 큐레이터, 우천 실내코스 담당)")
    priority: int = Field(ge=1, le=10, description="우선순위 숫자 (1이 가장 중요함)")
    instruction: str = Field(description="이 워커가 독립적으로 조사·작성할 구체적 하위 과제")


class OrchestratorPlan(BaseModel):
    """오케스트레이터가 돌려주는 전체 동적 분해 계획표(04-07 · 04-08)."""

    complexity: Literal["simple", "medium", "complex"] = Field(description="여행 요청 복잡도 판정")
    rationale: str = Field(description="이 개수만큼 하위 과제로 분해한 이유")
    tasks: List[SubTask] = Field(
        description="독립적으로 병렬 처리 가능한 하위 과제 목록 (단순 요청은 1개, 중간은 2~3개, 복합 요청은 5~7개 제안)"
    )


# ---------------------------------------------------------------------------
# 2. 사용량(토큰) 헬퍼 — 강의마다 달랐던 4종(_usage_tokens · _usage_counts · _tokens · _token_counts) 통일
# ---------------------------------------------------------------------------

_USAGE_SINK: contextvars.ContextVar[Optional[List[Tuple[int, int]]]] = contextvars.ContextVar("workflow_lab_usage_sink", default=None)


def usage_tuple(resp: Any) -> Tuple[int, int]:
    """응답 객체에서 ``(입력 토큰, 출력 토큰)`` 튜플을 꺼냅니다(사용량 정보가 없으면 ``(0, 0)``)."""
    u = extract_usage(resp)
    return u["input_tokens"], u["output_tokens"]


def _record(resp: Any) -> Any:
    """``with_usage`` 계측 중이면 이번 API 응답의 토큰 사용량을 기록하고, 응답은 그대로 돌려줍니다."""
    sink = _USAGE_SINK.get()
    if sink is not None:
        sink.append(usage_tuple(resp))
    return resp


def with_usage(fn: Callable[..., Any]) -> Callable[..., Tuple[Any, int, int]]:
    """함수를 감싸서 ``(원래 결과, 입력 토큰 합계, 출력 토큰 합계)``를 돌려주게 만드는 계측 래퍼입니다.

    04-09에서 만든 ``generate_draft`` · ``evaluate_draft``를 **이름 그대로** 재사용하면서
    04-10의 토큰 예산 가드레일에 필요한 사용량만 덧붙일 때 씁니다(함수를 새 이름으로 다시 쓰지 않음).

    Example:
        >>> measured_generate = with_usage(generate_draft)
        >>> draft, in_tok, out_tok = measured_generate(BRIEF, feedback_history)

    ※ 이 모듈의 함수(step1_extract · generate_draft · evaluate_draft)가 부른 API 호출만 집계됩니다.
    """

    @functools.wraps(fn)
    def _wrapped(*args: Any, **kwargs: Any) -> Tuple[Any, int, int]:
        sink: List[Tuple[int, int]] = []
        token = _USAGE_SINK.set(sink)
        try:
            result = fn(*args, **kwargs)
        finally:
            _USAGE_SINK.reset(token)
        return result, sum(i for i, _ in sink), sum(o for _, o in sink)

    return _wrapped


# ---------------------------------------------------------------------------
# 3. 경량 신호 점검(결정론적) — 토큰 경계 검사 3종 통일
# ---------------------------------------------------------------------------


def contains_exact_token(text: str, token: str) -> bool:
    """영문·숫자 앞뒤 경계를 지켜 토큰이 **정확히** 들어 있는지 검사합니다.

    ``"SPRING10"`` 안에 ``"SPRING"``이 들어 있다고 통과시키는 오탐을 막습니다.
    - ``(?<![A-Za-z0-9])``: 토큰 바로 앞 글자가 영문/숫자가 아닐 것
    - ``(?![A-Za-z0-9])``: 토큰 바로 뒤 글자가 영문/숫자가 아닐 것
    (한글로 시작·끝나는 토큰은 경계 검사 없이 부분 일치로 찾습니다.)

    Example:
        >>> contains_exact_token("할인코드 SPRING10 등록", "SPRING")
        False
    """
    if not token:
        return False
    prefix = r"(?<![A-Za-z0-9])" if re.match(r"[A-Za-z0-9]", token[0]) else ""
    suffix = r"(?![A-Za-z0-9])" if re.match(r"[A-Za-z0-9]", token[-1]) else ""
    return re.search(prefix + re.escape(token) + suffix, text) is not None


def check_keywords(text: str, keywords: List[str]) -> Dict[str, bool]:
    """키워드마다 ``contains_exact_token`` 결과를 ``{키워드: True/False}``로 돌려줍니다."""
    return {kw: contains_exact_token(text, kw) for kw in keywords}


def check_policy_signals(text: str) -> List[str]:
    """우천 대안이 '야외 피크닉 그대로 강행'처럼 **반대 방향**으로 바뀌지 않았는지 경고 목록으로 돌려줍니다."""
    warnings: List[str] = []
    if "우천" in text or "비가 오" in text:
        clauses = [c.strip() for c in re.split(r"[\n.!?]+", text) if c.strip()]
        scope = " ".join(c for c in clauses if ("우천" in c or "비가 오" in c or "피크닉" in c or "볼링장" in c))
        has_indoor = any(t in scope for t in ("전환", "취소", "변경", "실내", "볼링장", "대체"))
        has_forbidden = any(re.search(p, scope) for p in (r"그대로\s*강행", r"야외\s*(?:피크닉\s*)?강행", r"취소\s*없이\s*진행"))
        if has_forbidden or not has_indoor:
            warnings.append("우천 대안 극성 경고: 우천 시 실내 전환/취소 맥락이 없거나 야외 강행으로 서술됨")
    return warnings


def find_first_missing_step(steps: List[StepRecord], keywords: List[str]) -> Optional[str]:
    """단계 기록을 앞에서부터 보며 지정 키워드가 **처음 사라진 단계**를 알려 줍니다(없으면 None)."""
    if not keywords:
        return None
    for s in steps:
        if not s.keyword_hits:
            continue
        missing = [kw for kw in keywords if not s.keyword_hits.get(kw, False)]
        if missing:
            return f"Step {s.step_no} ({s.step_name})에서 누락 시작 → {', '.join(missing)}"
    return None


# ---------------------------------------------------------------------------
# 4. 프롬프트 체이닝 1단계 — 요구사항 추출
# ---------------------------------------------------------------------------

STEP1_INSTRUCTIONS = (
    "너는 모임 운영 요구사항 분석가야. 공지문을 쓰지 말고, 메모에서 모임명(event_name), "
    "안내 대상 회원, 참가비(fee_krw), 우천 대안(rain_plan), 프로모션 코드(promo_code), "
    "원문 그대로 유지할 코드·전화번호·금액(required_tokens), 불릿 개수/글자 수 제한, 금지어를 빠짐없이 JSON으로 추출해."
)


def step1_extract(raw_request: str, *, client: Any = None, model: str = MODEL) -> Tuple[NoticeRequirements, float, Dict[str, int]]:
    """원시 메모에서 공지문을 바로 쓰지 않고 **요구사항 JSON만** 추출합니다(프롬프트 체이닝 1단계).

    Returns:
        ``(NoticeRequirements, 소요 ms, 사용량 dict)``
    """
    cli = client or get_client()
    t0 = time.perf_counter()
    parsed = _record(
        cli.responses.parse(model=model, instructions=STEP1_INSTRUCTIONS, input=raw_request, text_format=NoticeRequirements, reasoning=REASONING_NONE, temperature=0.0)
    )
    ms = round((time.perf_counter() - t0) * 1000, 1)
    return parsed.output_parsed, ms, extract_usage(parsed)


# ---------------------------------------------------------------------------
# 5. 오케스트레이터 — 우선순위 배지와 워커 상한 클램프
# ---------------------------------------------------------------------------


def priority_badge(priority: int) -> str:
    """숫자 우선순위를 한국어 중요도 배지로 바꿉니다(1~2 상 · 3~4 중 · 5 이상 하)."""
    if priority <= 2:
        return "우선순위 상"
    if priority <= 4:
        return "우선순위 중"
    return "우선순위 하"


def clamp_plan(plan: OrchestratorPlan, max_workers: int = MAX_WORKERS) -> Dict[str, Any]:
    """모델이 몇 개를 제안하든 우선순위 순으로 정렬해 ``max_workers``개까지만 실행하도록 자르는 결정론적 가드레일.

    Returns:
        ``{"complexity", "proposed_count", "max_workers", "was_clamped", "executed_tasks", "dropped_tasks", "audit_note"}``
    """
    if max_workers < 1:
        raise ValueError("max_workers는 1 이상이어야 합니다.")
    # 우선순위(작을수록 중요) → 작업 ID 순으로 정렬해 동점이어도 항상 같은 순서가 되게 합니다
    sorted_tasks = sorted(plan.tasks, key=lambda t: (t.priority, t.task_id))
    executed, dropped = sorted_tasks[:max_workers], sorted_tasks[max_workers:]
    return {
        "complexity": plan.complexity,
        "proposed_count": len(plan.tasks),
        "max_workers": max_workers,
        "was_clamped": len(dropped) > 0,
        "executed_tasks": executed,
        "dropped_tasks": dropped,
        "audit_note": (
            f"모델이 {len(plan.tasks)}개 제안 → 상한 {max_workers}개 적용 ({len(dropped)}개 보류)"
            if dropped
            else f"모델이 {len(plan.tasks)}개 제안 → 상한({max_workers}개) 이내로 전부 실행"
        ),
    }


# ---------------------------------------------------------------------------
# 6. 평가자–최적화 루프 — 생성자·평가자
# ---------------------------------------------------------------------------


def hard_check_draft(
    draft: str,
    required_tokens: List[str],
    min_chars: int = 80,
    max_chars: int = 200,
    must_have_bullets: bool = True,
) -> List[str]:
    """(결정론적·API 없음) 필수 토큰·글자 수·불릿 규칙 위반 목록을 돌려줍니다. 빈 리스트면 하드 규칙 통과."""
    failures: List[str] = []
    for tok in required_tokens:
        if not contains_exact_token(draft, tok):
            failures.append(f"필수 항목 누락: '{tok}'")
    if len(draft) < min_chars:
        failures.append(f"글자 수 부족: 현재 {len(draft)}자 (최소 {min_chars}자 이상)")
    if len(draft) > max_chars:
        failures.append(f"글자 수 초과: 현재 {len(draft)}자 (최대 {max_chars}자 이하)")
    if must_have_bullets and not any(ln.strip().startswith("-") for ln in draft.splitlines()):
        failures.append("불릿(-) 형식 누락")
    return failures


EVALUATOR_INSTRUCTIONS = (
    "너는 꼼꼼한 당근마켓 중고거래 판매글 & 모임 초대장 품질 평가자(Evaluator)야.\n"
    "[채점 루브릭 - 총 100점]\n"
    "- 가격·직거래 희망 장소·사용감 솔직 표기 정확성 (40점)\n"
    "- 불릿(-) 정리 및 글자 수 상·하한 준수 (30점)\n"
    "- 친근하고 예의 바른 동네 이웃 말투 (30점)\n"
    "규칙: Python 사전 검사 위반 목록이 1건이라도 있으면 passed=False, score는 70 이하로 채점하고, "
    "작성자가 바로 고칠 수 있도록 누락 항목과 수정 방향을 specific_feedback에 구체적으로 적어."
)


def evaluate_draft(
    draft: str,
    required_tokens: List[str],
    min_chars: int = 80,
    max_chars: int = 200,
    must_have_bullets: bool = True,
    *,
    client: Any = None,
    model: str = MODEL,
) -> EvaluationResult:
    """Python 하드 규칙 사전 검사 + LLM 루브릭 채점을 결합한 하이브리드 평가자(04-09).

    하드 규칙을 위반했는데 모델이 ``passed=True``로 오판하면 Python이 최종적으로 ``False``로 바로잡습니다.
    """
    hard_failures = hard_check_draft(draft, required_tokens, min_chars, max_chars, must_have_bullets)
    cli = client or get_client()
    parsed = _record(
        cli.responses.parse(
            model=model,
            instructions=EVALUATOR_INSTRUCTIONS,
            input=f"[초안 (길이 {len(draft)}자)]\n{draft}\n\n[Python 사전 검사 위반 목록]\n{hard_failures if hard_failures else '없음'}",
            text_format=EvaluationResult,
            reasoning=REASONING_NONE,
            temperature=0.0,
        )
    )
    verdict: EvaluationResult = parsed.output_parsed
    return enforce_hard_rules(verdict, hard_failures)


def enforce_hard_rules(verdict: EvaluationResult, hard_failures: List[str]) -> EvaluationResult:
    """하드 실패·점수·누락 항목과 passed를 일관되게 정규화합니다."""
    missing = list(dict.fromkeys([*hard_failures, *verdict.missing_items]))
    score = min(verdict.score, 65) if hard_failures else verdict.score
    if missing:
        score = min(score, 84)
    feedback = verdict.specific_feedback
    if hard_failures:
        feedback += "\nPython 검사: " + "; ".join(hard_failures)
    return EvaluationResult(
        passed=score >= 85 and not missing,
        score=score,
        missing_items=missing,
        specific_feedback=feedback,
    )


def validate_constraints(min_chars: int, max_chars: int, max_iters: int,
                         max_total_tokens: Optional[int] = None) -> None:
    """API 호출 전에 길이·회차·선택적 토큰 기준선의 유효성을 검사합니다."""
    if min_chars < 0 or max_chars < min_chars:
        raise ValueError("0 <= min_chars <= max_chars 조건을 만족해야 합니다.")
    if not (1 <= max_iters <= 10):
        raise ValueError("max_iters는 1~10 사이여야 합니다.")
    if max_total_tokens is not None and max_total_tokens <= 0:
        raise ValueError("max_total_tokens는 양수여야 합니다.")


def generate_draft(
    brief: str,
    feedback_history: List[str],
    force_weak_first: bool = False,
    *,
    client: Any = None,
    model: str = MODEL,
) -> str:
    """생성자(Generator): 피드백 이력이 있으면 지적 사항을 최우선으로 반영해 새 초안을 씁니다(04-09).

    ``force_weak_first=True``면 첫 시도(피드백 없음)에 일부러 부실한 줄글 초안을 만들어 루프 작동을 관찰합니다.
    """
    cli = client or get_client()
    if force_weak_first and not feedback_history:
        resp = _record(
            cli.responses.create(model=model, instructions="요청 내용을 보고 불릿(-) 없이 짧은 줄글로만 대충 작성해 줘.", input=brief, reasoning=REASONING_NONE, temperature=0.4)
        )
        return resp.output_text.strip()

    history_block = ""
    if feedback_history:
        history_block = "\n\n[이전 시도와 평가자 피드백 — 지적된 항목을 빠짐없이 고쳐 새 버전을 작성하세요]\n" + "\n".join(feedback_history)
    resp = _record(
        cli.responses.create(
            model=model,
            instructions=(
                "너는 친근하고 정직한 당근마켓 판매글·모임 초대장 작성자(Generator)야. "
                "요청된 필수 정보(가격·장소·사용감 등)·불릿(-)·글자 수 범위를 모두 지켜 친근한 이웃 말투로 본문만 출력해. "
                "이전 평가 피드백이 있으면 모든 지적 사항을 최우선으로 반영해."
            ),
            input=brief + history_block,
            reasoning=REASONING_NONE,
            temperature=0.2,
        )
    )
    return resp.output_text.strip()
