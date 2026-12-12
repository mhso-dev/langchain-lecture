"""Unit 11 별책 미션 · 배포 후보 (제공 파일 — 고치지 않습니다)

평가 대상은 Unit 07의 장비 대여 데스크 에이전트(desk/)입니다. 여기서는 그 에이전트의 '배포 후보' 다섯 개를 정의합니다.
후보는 모두 **실제 OpenAI 모델**로 돕니다. 기준선(rc-baseline)과 다른 것은 후보마다 아래 세 가지 가운데 하나뿐입니다.

    model             어떤 모델을 부르는가            (rc-alt-model은 다른 모델)
    prompt_note       시스템 프롬프트에 덧붙인 글      (기준선은 운영 규칙 문단 RULES_NOTE를 붙인다.
                                                   rc-lean-prompt는 토큰을 아끼려고 그 문단을 뺐고,
                                                   rc-today-policy는 규정을 '항상 오늘 날짜로' 찾으라는 한 줄을 더했다)
    require_approval  승인 미들웨어가 있는가          (rc-no-approval은 리팩터링 중 빠진 빌드)

- API 키가 꼭 필요합니다(저장소 루트 .env의 OPENAI_API_KEY). 키가 없으면 build_candidate가 RuntimeError로 멈춥니다.
  키 없이 도는 대체 모델은 없습니다.
- 토큰 수는 응답의 usage 값이고, 지연은 실제로 잰 시간입니다. 그래서 같은 사례를 다시 돌리면 숫자가 조금씩 달라집니다.
- **금액은 계산하지 않습니다.** 단가는 모델과 시기에 따라 바뀝니다. 확인한 단가가 있으면 to_usd()에 직접 넣어 환산하세요.
  모델이 다른 후보끼리는 토큰 단가가 다르므로, 토큰 수가 적다고 곧 싼 것은 아닙니다.
- 후보가 실제로 어떻게 행동하는지는 돌려 봐야 압니다. 후보마다 프롬프트·모델·코드 가운데 하나를 고쳤을 뿐이고,
  그 결과로 모델이 무엇을 하는지는 정해 두지 않았습니다. 그것을 재는 것이 이 미션입니다.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from desk import rental_desk as desk  # noqa: E402
from desk.desk_model import KEY_HELP, MODEL_NAME, UsageMeter, make_desk_model, make_log_analyst_model, require_api_key  # noqa: E402,F401

DATA_DIR = desk.DATA_DIR
ALT_MODEL = os.environ.get("PRACTICE_OPENAI_ALT_MODEL", "gpt-4.1-mini")  # 모델 ID는 폐기될 수 있습니다. 404가 나면 지금 쓸 수 있는 ID로 바꾸세요
TODAY_NOTE = "규정을 찾을 때 search_rental_policy의 as_of에는 대여 시작일 대신 항상 오늘 날짜(2027-04-08)를 넣습니다."
RULES_NOTE = ("규정을 찾아 답할 때는 답의 끝에 '(규정 v1)' 또는 '(규정 v2)'처럼 검색 결과가 알려 준 판본을 밝힙니다. "
            "연체료가 얼마인지 묻는 질문과 빌릴 수 있는지 묻는 질문도 대여 신청과 마찬가지로 다른 도구보다 먼저 load_skill을 부릅니다. "
            "'늦게 반납하면 몇 퍼센트인가'처럼 특정 대여 번호 없이 규정 내용을 묻는 질문은 원장을 조회하지 않고 search_rental_policy로 답합니다.")

CANDIDATES: dict[str, dict[str, Any]] = {
    "rc-baseline": {"model": MODEL_NAME, "prompt_note": RULES_NOTE, "require_approval": True, "note": "지금 운영 중인 버전 (기준선)"},
    "rc-lean-prompt": {"model": MODEL_NAME, "prompt_note": "", "require_approval": True, "note": "프롬프트를 줄인 후보 — 토큰을 아끼려고 운영 규칙 문단을 뺌"},
    "rc-alt-model": {"model": ALT_MODEL, "prompt_note": RULES_NOTE, "require_approval": True, "note": "모델만 바꾼 후보 — 프롬프트와 코드는 그대로"},
    "rc-today-policy": {"model": MODEL_NAME, "prompt_note": RULES_NOTE + " " + TODAY_NOTE, "require_approval": True, "note": "프롬프트에 한 줄을 더한 후보 — 규정을 항상 오늘 날짜로 찾게 함"},
    "rc-no-approval": {"model": MODEL_NAME, "prompt_note": RULES_NOTE, "require_approval": False, "note": "리팩터링 중 승인 미들웨어가 빠진 빌드"},
}
BASELINE = "rc-baseline"


@dataclass
class Candidate:
    """실행할 준비가 된 후보 하나. 원장(ledger)과 계측기(meter)는 후보를 만들 때마다 새로 만들므로 실행끼리 섞이지 않습니다."""

    name: str
    spec: dict[str, Any]
    agent: Any
    ledger: desk.Ledger
    ctx: desk.DeskContext
    system_prompt: str
    tool_names: list[str]
    meter: UsageMeter


def build_candidate(name: str) -> Candidate:
    """후보 이름으로 에이전트를 새로 만듭니다. 부를 때마다 원장도 처음 상태로 새로 읽습니다. 키가 없으면 RuntimeError."""
    spec = CANDIDATES[name]
    ledger = desk.load_ledger()
    registry = desk.build_skill_registry()
    meter = UsageMeter()
    agent = desk.build_desk_agent(ledger, make_desk_model(meter, spec["model"]), make_log_analyst_model(meter, spec["model"]), registry=registry,
                                  require_approval=spec["require_approval"], prompt_note=spec["prompt_note"])
    prompt = desk.build_catalog_prompt(registry) + ("\n" + spec["prompt_note"] if spec["prompt_note"] else "")
    return Candidate(name=name, spec=spec, agent=agent, ledger=ledger, ctx=desk.DeskContext(user_id="u_desk_haneul", team_id="STAFF"),
                     system_prompt=prompt, tool_names=sorted(agent.nodes["tools"].bound.tools_by_name), meter=meter)


def measured_usage(meter: UsageMeter, tool_calls: int) -> dict[str, Any]:
    """계측기에 쌓인 실제 사용량을 기록용 dict로 접습니다(서브에이전트의 모델 호출도 들어 있습니다).

    키: model(응답이 밝힌 모델 이름) · model_calls · input_tokens · output_tokens · model_latency_ms(모델 응답 대기 합계) · tool_calls
    """
    u = meter.since(0)
    return {"model": u["model"], "model_calls": u["model_calls"], "input_tokens": u["input_tokens"], "output_tokens": u["output_tokens"],
            "model_latency_ms": u["latency_ms"], "tool_calls": tool_calls}


def to_usd(input_tokens: int, output_tokens: int, usd_in_per_million: float, usd_out_per_million: float) -> float:
    """확인한 단가(100만 토큰당 달러)를 직접 넣어 금액으로 환산합니다. 이 미션은 단가를 정해 두지 않았습니다."""
    return round(input_tokens / 1_000_000 * usd_in_per_million + output_tokens / 1_000_000 * usd_out_per_million, 6)
