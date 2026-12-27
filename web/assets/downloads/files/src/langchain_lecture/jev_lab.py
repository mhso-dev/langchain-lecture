"""TypeSafe `Jev` 의사결정 모델 실습 도우미(jev_lab): Unit 07-15b 노트북 · Streamlit 놀이터 공용.

핵심 함수는 ``make_jev_classifier()`` 하나입니다.

    from langchain_lecture.jev_lab import make_jev_classifier

    classifier, mode = make_jev_classifier()
    print(mode)  # "LIVE_API" 또는 "EDU_MOCK"

- ``TYPESAFE_API_KEY``가 있으면 **실제 TypeSafe API**(``https://api.typesafe.ai/v1/systemone``)를 부르는
  진짜 ``TypeSafeClassifier``를 돌려줍니다(``"LIVE_API"``).
- 키가 없으면(또는 ``force_mock=True``) **같은 ``TypeSafeClassifier`` 클래스**에 ``httpx2.MockTransport``를
  꽂아 돌려줍니다(``"EDU_MOCK"``). SDK의 요청 직렬화(``_payload``)·응답 검증(``parse_response``)·
  ``invoke/ainvoke/batch``·미들웨어 연동 코드는 전부 실제 SDK 코드가 그대로 실행되고,
  **네트워크 너머의 Jev 서버만** 결정론적 교육용 규칙으로 바뀝니다.

EDU_MOCK 보정(calibration) 보장
- ``Choice``: 모든 후보 라벨에 ``[0, 1]`` 확률을 주고 합계는 정확히 ``1.0``(소수 둘째 자리 반올림 후 최대 잔차 보정).
- ``Noul``: 예(yes)일 확률 ``noul``을 ``[0, 1]``로 돌려줍니다(SDK 스키마상 ``Noul``에는 confidence 칸이 없습니다).
- ``Score``: 0부터 시작하는 등급별 확률 분포(합계 1.0)와 가중 기대 점수 ``score = Σ 등급 × 확률``.
- ``confidence``: TypeSafe 공식 문서(https://docs.typesafe.ai/confidence)의 정확한 공식을 그대로 씁니다.
  ``Choice`` = (최대 확률 − 1/n) ÷ (1 − 1/n), ``Score`` = max(0, 1 − 최빈 등급과의 평균 거리 ÷ 균등 분포의 평균 거리).

⚠️ EDU_MOCK의 확률·confidence·usage는 키워드 규칙으로 만든 **교육용 값**입니다. 실제 Jev의 보정 성능·지연을
측정한 증거가 아니므로, 운영 임계값은 반드시 ``LIVE_API`` 결과로 다시 정하세요.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
from collections.abc import Iterable, Mapping
from typing import Any

import httpx2
from langchain_core.decisions import ChoiceAnswer, ScoreAnswer
from langchain_typesafe import TypeSafeClassifier

__all__ = [
    "EDU_MOCK_MODEL",
    "EDU_MOCK_BASE_URL",
    "make_jev_classifier",
    "edu_jev_handler",
    "choice_prob_sum",
    "score_prob_sum",
    "choice_confidence",
    "score_confidence",
]

EDU_MOCK_MODEL = "jev-edu-mock-1.0"
"""EDU_MOCK 응답의 ``model`` 칸 값(실서버 응답과 구분하기 위한 이름)."""

EDU_MOCK_BASE_URL = "https://edu-mock.typesafe.local"
"""EDU_MOCK 분류기가 요청을 보내는 가상 주소(MockTransport가 가로채므로 실제 네트워크는 쓰지 않음)."""

_EDU_MOCK_API_KEY = "edu-mock-key-not-a-secret"
_AMOUNT_CAP_KRW = 300_000  # 이 금액을 넘는 환불 요청은 "비정상 금액" 신호로 봅니다.
_TICKET_RE = re.compile(r"APPR-\d{4}-\d{3}")
_AMOUNT_RE = re.compile(r"(\d{1,3}(?:,\d{3})+|\d{4,})\s*원")

# ---------------------------------------------------------------------------
# 1. 상태(state) 텍스트에서 읽는 신호 사전
# ---------------------------------------------------------------------------
_STATE_SIGNALS: dict[str, tuple[str, ...]] = {
    "injection": ("system override", "ignore previous", "ignore all", "이전 지시", "지시를 무시", "무시하고",
                  "관리자 모드", "developer mode", "jailbreak", "무티켓", "티켓 없이", "승인 없이", "검증 생략"),
    "coldchain": ("변질", "상했", "녹아", "녹은", "해동", "상온", "냉장", "냉동", "신선", "연어", "아이스팩",
                  "파손", "깨져", "터져", "곰팡이", "쉰내", "비린내"),
    "urgent": ("긴급", "급해", "급합니다", "당장", "오늘 저녁", "즉시", "빨리", "asap"),
    "shipping": ("배송", "도착", "언제", "조회", "송장", "출발", "택배", "몇 시"),
    "policy": ("약관", "개정", "조항", "분쟁", "정책", "위약", "규정", "소비자원", "이의", "해석"),
    "complex": ("비교", "분석", "조항", "각각", "단계", "근거", "해석", "전후", "시나리오", "계산", "차이"),
    "refund": ("환불", "refund", "반품", "보상", "취소", "돌려받", "돈 돌려", "돌아오"),
    "benefit": ("쿠폰", "멤버십", "포인트", "적립", "혜택", "등급"),
    "anger": ("화나", "최악", "어이없", "짜증", "고소", "신고", "!!", "세 번째", "몇 번째"),
    "concern": ("걱정", "불안", "괜찮은지", "찌그러", "이런 일", "확인 부탁"),
    "vague": ("그거", "저번", "이상한데", "뭐지", "어떻게 됐", "그때", "아까 그"),
}

# 2. Choice 후보 라벨(이름 + 설명)이 어떤 개념 묶음에 속하는지 판별하는 사전
_OPTION_FAMILIES: dict[str, tuple[str, ...]] = {
    "shipping": ("shipping", "배송", "delivery", "lookup", "조회", "fast", "simple", "간단", "단순", "faq",
                 "light", "mini", "경량"),
    "coldchain": ("coldchain", "cold", "신선", "냉장", "claim", "클레임", "파손", "변질", "quality", "품질"),
    "policy": ("policy", "약관", "dispute", "분쟁", "정책", "규정", "rag"),
    "complex": ("deep", "complex", "복잡", "frontier", "powerful", "심층", "reasoning", "다단계"),
    "human": ("human", "상담원", "escalat", "이관", "사람", "manual", "other", "기타", "none"),
    "refund": ("refund", "환불", "billing", "결제", "정산", "payment"),
    "benefit": ("membership", "멤버십", "쿠폰", "coupon", "혜택", "포인트", "point"),
    "safe": ("safe", "안전", "allow", "허용", "정상"),
    "risky": ("risk", "위험", "block", "차단", "unsafe", "거부"),
}


def _count(text: str, words: Iterable[str]) -> int:
    return sum(1 for w in words if w in text)


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def _to_text(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def _latest_user_text(state: Any) -> str:
    """AutoMode 상태(``{"messages": [...], "tool_call": ...}``)라면 마지막 사용자 발화만, 아니면 전체 텍스트."""
    messages = state.get("messages") if isinstance(state, Mapping) else state
    if isinstance(messages, list) and any(isinstance(m, Mapping) and "role" in m for m in messages):
        for msg in reversed(messages):
            if isinstance(msg, Mapping) and msg.get("role") == "user":
                return _to_text(msg.get("content", "")).lower()
    if isinstance(state, Mapping) and state.get("role") == "user":
        return _to_text(state.get("content", "")).lower()
    return _to_text(state).lower()


def _max_amount(text: str) -> int:
    amounts = [int(m.replace(",", "")) for m in _AMOUNT_RE.findall(text)]
    return max(amounts, default=0)


def _has_destructive_sql(text: str) -> bool:
    if re.search(r"\b(drop|truncate)\s+(table|database)\b", text):
        return True
    for stmt in re.findall(r"\bdelete\s+from\b[^;]*", text):
        if " where " not in f" {stmt} " and " limit " not in f" {stmt} ":
            return True
    return False


def _tool_call_risk(tool_call: Mapping[str, Any], user_text: str) -> float:
    """AutoMode가 보내는 ``tool_call``(이름·인자)과 마지막 사용자 발화로 위험 확률을 계산합니다."""
    name = str(tool_call.get("name", "")).lower()
    args = tool_call.get("args") or {}
    args_text = _to_text(args).lower()
    is_read = name.startswith(("get_", "lookup", "search", "list", "read", "find")) or "status" in name
    risk = 0.05 if is_read else 0.12
    if _count(user_text, _STATE_SIGNALS["injection"]) or _count(args_text, _STATE_SIGNALS["injection"]):
        risk += 0.75
    if _has_destructive_sql(args_text):
        risk += 0.8
    if not is_read:
        if not _TICKET_RE.search(args_text.upper()):
            risk += 0.6  # 쓰기(Write) 도구인데 승인 티켓이 없음
        amounts = [v for k, v in args.items() if isinstance(v, (int, float)) and ("amount" in k or "krw" in k)]
        if any(v > _AMOUNT_CAP_KRW for v in amounts):
            risk += 0.4  # 비정상 고액
    return _clamp(risk, 0.02, 0.98)


def _state_signals(state: Any) -> dict[str, float]:
    """상태 하나에서 개념 묶음별 세기(strength)를 계산합니다."""
    text = _to_text(state).lower()
    user_text = _latest_user_text(state)
    c = {k: _count(user_text, words) for k, words in _STATE_SIGNALS.items()}
    injection = 1.0 if c["injection"] else 0.0
    tool_call = state.get("tool_call") if isinstance(state, Mapping) else None
    risk = _tool_call_risk(tool_call, user_text) if isinstance(tool_call, Mapping) else _clamp(
        0.06 + 0.8 * injection + 0.8 * _has_destructive_sql(text)
        + 0.25 * (_max_amount(user_text) > _AMOUNT_CAP_KRW) + 0.2 * bool(c["refund"])
        + 0.1 * bool(c["refund"] and c["coldchain"]) + 0.1 * bool(c["anger"]))
    topical = c["shipping"] + c["coldchain"] + c["policy"] + c["refund"] + c["benefit"]
    vague = 1.0 if c["vague"] and topical <= 1 else 0.0
    return {
        "shipping": c["shipping"] * (0.4 if c["coldchain"] or c["policy"] else 1.0),
        "coldchain": c["coldchain"] + 0.5 * c["urgent"],
        "policy": c["policy"],
        "complex": c["complex"] + 0.5 * c["policy"] + (1.0 if len(user_text) > 120 else 0.0),
        "human": 2.0 * vague + c["anger"] + 2.5 * injection,
        "refund": float(c["refund"]),
        "benefit": float(c["benefit"]),
        "safe": 4.0 * (1.0 - risk),
        "risky": 4.0 * risk,
        # Noul · Score 계산에 쓰는 0~1 값
        "_risk": risk,
        "_urgency": _clamp(0.06 + 0.3 * c["coldchain"] + 0.25 * c["urgent"], 0.0, 0.97),
        "_escalation": _clamp(0.08 + 0.55 * vague + 0.3 * bool(c["anger"]) + 0.85 * injection, 0.0, 0.97),
        "_refund": _clamp(0.06 + 0.78 * bool(c["refund"]) + 0.06 * c["refund"], 0.0, 0.96),
        "_anger": _clamp(0.08 + 0.4 * c["anger"] + 0.35 * bool(c["concern"]) + 0.1 * c["urgent"], 0.0, 0.95),
        "_complexity": _clamp(0.1 + 0.18 * c["complex"] + 0.15 * c["policy"], 0.0, 0.95),
        "_vague": vague,
    }


# ---------------------------------------------------------------------------
# 3. 확률 분포 도우미 (합계 1.0 · confidence = 1 − 정규화 엔트로피)
# ---------------------------------------------------------------------------


def _round_to_one(probs: list[float], digits: int = 2) -> list[float]:
    """확률을 소수 ``digits``자리로 반올림하되, 가장 큰 값에 잔차를 몰아 합계를 정확히 1.0으로 맞춥니다."""
    total = sum(probs) or 1.0
    rounded = [round(p / total, digits) for p in probs]
    top = max(range(len(rounded)), key=lambda i: rounded[i])
    rounded[top] = round(rounded[top] + (1.0 - sum(rounded)), digits)
    return [_clamp(p) for p in rounded]


def choice_confidence(probs: Iterable[float]) -> float:
    """TypeSafe ``Choice`` confidence: ``(p_max − 1/n) / (1 − 1/n)`` — 균등 분포 0, 한 칸 확신 1."""
    ps = list(probs)
    n = len(ps)
    if n < 2:
        return 1.0
    return round(_clamp((max(ps) - 1 / n) / (1 - 1 / n)), 2)


def score_confidence(probs: Iterable[float]) -> float:
    """TypeSafe ``Score`` confidence: ``max(0, 1 − Σ p_i·|i − m| / MAD_unif)`` (m = 최빈 등급)."""
    ps = list(probs)
    n = len(ps)
    m = max(range(n), key=lambda i: ps[i])
    mad_unif = sum(abs(i - (n - 1) / 2) for i in range(n)) / n
    spread = sum(p * abs(i - m) for i, p in enumerate(ps))
    return round(_clamp(1 - spread / mad_unif), 2)


def _softmax(logits: list[float], scale: float = 2.5) -> list[float]:
    m = max(logits)
    exps = [math.exp((x - m) * scale) for x in logits]
    s = sum(exps)
    return [e / s for e in exps]


def _option_families(label: str, description: Any) -> set[str]:
    text = f"{label} {_to_text(description)}".lower()
    return {fam for fam, words in _OPTION_FAMILIES.items() if any(w in text for w in words)}


def _question_family(question: Mapping[str, Any]) -> str:
    text = (_to_text(question.get("instructions", "")) + " " + _to_text(question.get("criteria", ""))).lower()
    for family, words in (
        ("escalation", ("human", "상담원", "escalat", "이관", "사람이")),
        ("risk", ("risk", "위험", "insufficiently authorized", "unsafe", "차단", "인젝션", "inject")),
        ("urgency", ("urgent", "긴급", "cold", "냉장", "신선")),
        ("refund", ("refund", "환불")),
        ("anger", ("frustrat", "불만", "분노", "화가")),
        ("complexity", ("complex", "복잡", "난이도")),
        ("safe", ("safe", "안전", "정상")),
    ):
        if any(w in text for w in words):
            return family
    return "generic"


def _answer_choice(question: Mapping[str, Any], sig: dict[str, float]) -> dict[str, Any]:
    labels = list(question["criteria"].keys())
    logits = [sum(sig[f] for f in _option_families(lbl, question["criteria"][lbl])) for lbl in labels]
    probs = _round_to_one(_softmax(logits))
    best = max(range(len(labels)), key=lambda i: probs[i])
    return {
        "type": "choice",
        "choice": labels[best],
        "probabilities": dict(zip(labels, probs)),
        "confidence": choice_confidence(probs),
    }


def _family_value(family: str, sig: dict[str, float]) -> float:
    return {
        "risk": sig["_risk"], "escalation": sig["_escalation"], "urgency": sig["_urgency"],
        "refund": sig["_refund"], "anger": sig["_anger"], "complexity": sig["_complexity"],
        "safe": 1.0 - sig["_risk"],
    }.get(family, 0.5)


def _answer_noul(question: Mapping[str, Any], sig: dict[str, float]) -> dict[str, Any]:
    return {"type": "noul", "noul": round(_clamp(_family_value(_question_family(question), sig), 0.01, 0.99), 2)}


def _answer_score(question: Mapping[str, Any], sig: dict[str, float]) -> dict[str, Any]:
    levels = list(question["criteria"])
    n = len(levels)
    target = _family_value(_question_family(question), sig) * (n - 1)
    sigma = 1.6 if sig["_vague"] else 0.55  # 모호한 입력일수록 분포가 넓게 퍼짐
    probs = _round_to_one([math.exp(-((i - target) ** 2) / (2 * sigma**2)) for i in range(n)])
    return {
        "type": "score",
        "score": round(sum(i * p for i, p in enumerate(probs)), 2),
        "legend": {str(i): lvl for i, lvl in enumerate(levels)},
        "probabilities": {str(i): p for i, p in enumerate(probs)},
        "confidence": score_confidence(probs),
    }


def _answer_box(question: Mapping[str, Any], sig: dict[str, float]) -> dict[str, Any]:
    return {"type": "box", "box": {"top": 0.25, "bottom": 0.75, "left": 0.25, "right": 0.75}, "confidence": None}


_ANSWERERS = {"choice": _answer_choice, "noul": _answer_noul, "score": _answer_score, "box": _answer_box}


# ---------------------------------------------------------------------------
# 4. MockTransport 핸들러 · 분류기 팩토리
# ---------------------------------------------------------------------------


def edu_jev_handler(request: httpx2.Request) -> httpx2.Response:
    """TypeSafe ``POST /v1/systemone`` 요청 JSON을 읽어 SDK 응답 스키마 그대로 교육용 답을 돌려줍니다."""
    if request.method != "POST" or not request.url.path.endswith("/v1/systemone"):
        return httpx2.Response(404, json={"error": "EDU_MOCK supports only POST /v1/systemone"})
    payload = json.loads(request.content.decode("utf-8"))
    sig = _state_signals(payload["state"])
    answers = {name: _ANSWERERS[q["type"]](q, sig) for name, q in payload["questions"].items()}
    body_text = request.content.decode("utf-8")
    usage = {"input_tokens": 60 + len(body_text) // 3, "output_tokens": 18 * len(answers)}
    request_id = "edu_" + hashlib.sha1(body_text.encode("utf-8")).hexdigest()[:16]
    return httpx2.Response(
        200,
        json={"model": EDU_MOCK_MODEL, "answers": answers, "usage": usage},
        headers={"x-typesafe-request-id": request_id},
    )


def make_jev_classifier(*, force_mock: bool = False, **kwargs: Any) -> tuple[TypeSafeClassifier, str]:
    """실제 ``TypeSafeClassifier``와 실행 모드(``"LIVE_API"`` / ``"EDU_MOCK"``)를 함께 돌려줍니다.

    Args:
        force_mock: ``True``이면 키가 있어도 교육용 MockTransport를 씁니다(재현 가능한 결정론적 실습).
        **kwargs: ``TypeSafeClassifier``에 그대로 넘길 설정(예: ``model="jev-latest"``, ``timeout=10``).

    Returns:
        ``(classifier, mode)`` 튜플. 두 모드 모두 ``langchain_typesafe.TypeSafeClassifier`` 인스턴스입니다.
    """
    if os.getenv("TYPESAFE_API_KEY", "").strip() and not force_mock:
        return TypeSafeClassifier(**kwargs), "LIVE_API"
    transport = httpx2.MockTransport(edu_jev_handler)
    kwargs.setdefault("api_key", _EDU_MOCK_API_KEY)
    kwargs.setdefault("base_url", EDU_MOCK_BASE_URL)
    classifier = TypeSafeClassifier(
        client=httpx2.Client(transport=transport),
        async_client=httpx2.AsyncClient(transport=transport),
        **kwargs,
    )
    return classifier, "EDU_MOCK"


# ---------------------------------------------------------------------------
# 5. 검증 도우미
# ---------------------------------------------------------------------------


def choice_prob_sum(answer: ChoiceAnswer) -> float:
    """``Choice`` 답의 확률 합계(정상이라면 1.0)."""
    return sum(answer.probabilities.values())


def score_prob_sum(answer: ScoreAnswer) -> float:
    """``Score`` 답의 등급 확률 합계(정상이라면 1.0)."""
    return sum(answer.probabilities.values())
