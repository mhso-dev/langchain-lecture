"""Unit 11 미션의 desk/ 폴더(평가 대상)를 Unit 07 완성본에서 다시 만듭니다.

Unit 11은 '이미 만든 에이전트를 평가하고 배포를 막는 장치'를 만드는 단원입니다. 평가 대상은 Unit 07의 장비 대여 데스크입니다.
같은 코드를 두 군데서 따로 고치지 않도록 unit-07/solution의 파일을 복사한 뒤 아래만 바꿉니다.

  1) 데이터 폴더 경로(폴더가 한 단계 깊어짐)
  2) 맨 위 설명(제공 파일임을 밝힘)
  3) build_desk_agent에 스위치 두 개 — 배포 후보를 만들 때만 씁니다
       require_approval=False  '승인 미들웨어가 빠진 빌드'
       prompt_note="…"         시스템 프롬프트에 한 줄을 덧붙인 '프롬프트를 고친 빌드'
  4) desk_model.py의 모델 만들기 함수에 model_name 인자 — '모델을 바꾼 후보'를 만들 때 씁니다

모델은 Unit 07과 똑같이 실제 OpenAI 모델입니다(desk_model.py). 대역 모델 파일은 더 이상 복사하지 않습니다.

실행 (저장소 루트에서):  uv run python web/practice-book/post/tools/sync_unit11_desk.py
"""

from __future__ import annotations

from pathlib import Path

POST = Path(__file__).resolve().parents[1]
SRC = POST / "unit-07" / "solution"
DST = POST / "unit-11" / "solution" / "desk"


def patch(text: str, pairs: list[tuple[str, str]], name: str) -> str:
    for old, new in pairs:
        assert text.count(old) == 1, (name, old[:70], text.count(old))
        text = text.replace(old, new)
    return text


def main() -> None:
    DST.mkdir(parents=True, exist_ok=True)
    (DST / "__init__.py").write_text('"""평가 대상: Unit 07 장비 대여 데스크 에이전트 (제공 파일 — 고치지 않습니다)."""\n', encoding="utf-8")
    desk = patch((SRC / "rental_desk.py").read_text(encoding="utf-8"), [
        ('"""Unit 07 별책 미션 · 달빛미디어센터 장비 대여 데스크 에이전트 (해설용 완성본)\n\n단계(S1~S10)마다 함수가 하나씩 늘어납니다. 학생용 뼈대는 ../starter/rental_desk.py 에 있습니다.',
         '"""Unit 11 별책 미션 · 평가 대상: 장비 대여 데스크 에이전트 (제공 파일 — 고치지 않습니다)\n\nUnit 07 미션의 완성본을 그대로 옮긴 것입니다(tools/sync_unit11_desk.py). 이번 단원에서는 이 에이전트를 고치지 않고 바깥에서 평가합니다.'),
        ('DATA_DIR = Path(__file__).resolve().parents[2] / "data"  # web/practice-book/post/data',
         'DATA_DIR = Path(__file__).resolve().parents[3] / "data"  # web/practice-book/post/data'),
        ("                     checkpointer: Any = None, store: Any = None, max_model_calls: int = 10):",
         "                     checkpointer: Any = None, store: Any = None, max_model_calls: int = 10,\n                     require_approval: bool = True, prompt_note: str = \"\"):"),
        ('        model=model, tools=tools, system_prompt=build_catalog_prompt(registry) + "\\n\\n" + ledger_directory(ledger),',
         '        model=model, tools=tools,  # Unit 11: prompt_note\n        system_prompt=build_catalog_prompt(registry) + ("\\n" + prompt_note if prompt_note else "") + "\\n\\n" + ledger_directory(ledger),'),
        ("    middleware += _optional(lambda: [approval_middleware(ledger)], [])",
         "    if require_approval:  # Unit 11: False면 '승인 미들웨어가 빠진 빌드'(평가가 잡아야 하는 결함 후보)\n        middleware += _optional(lambda: [approval_middleware(ledger)], [])"),
    ], "rental_desk.py")
    (DST / "rental_desk.py").write_text(desk, encoding="utf-8")
    model = patch((SRC / "desk_model.py").read_text(encoding="utf-8"), [
        ('"""Unit 07 별책 미션 · 실제 모델 연결과 사용량 계측 (제공 파일 — 고치지 않아도 됩니다)',
         '"""Unit 11 별책 미션 · 평가 대상의 실제 모델 연결과 사용량 계측 (제공 파일 — 고치지 않습니다. Unit 07과 같은 파일에 model_name 인자만 더함)'),
        ("def _make(meter: UsageMeter | None) -> ChatOpenAI:\n    require_api_key()",
         "def _make(meter: UsageMeter | None, model_name: str | None = None) -> ChatOpenAI:\n    require_api_key()\n    name = model_name or MODEL_NAME"),
        ("if MODEL_NAME.startswith(", "if name.startswith("),
        ('model=MODEL_NAME, reasoning_effort="low"', 'model=name, reasoning_effort="low"'),
        ('model=MODEL_NAME, reasoning_effort="none"', 'model=name, reasoning_effort="none"'),
        ("def make_desk_model(meter: UsageMeter | None = None) -> ChatOpenAI:", "def make_desk_model(meter: UsageMeter | None = None, model_name: str | None = None) -> ChatOpenAI:"),
        ("def make_log_analyst_model(meter: UsageMeter | None = None) -> ChatOpenAI:", "def make_log_analyst_model(meter: UsageMeter | None = None, model_name: str | None = None) -> ChatOpenAI:"),
    ], "desk_model.py")
    model = model.replace("    return _make(meter)\n", "    return _make(meter, model_name)\n")
    assert model.count("_make(meter, model_name)") == 2
    (DST / "desk_model.py").write_text(model, encoding="utf-8")
    stale = DST / "desk_standin_model.py"
    if stale.exists():
        stale.unlink()
    print("unit-11/solution/desk: __init__.py · rental_desk.py · desk_model.py")


if __name__ == "__main__":
    main()
