"""Unit 04 워크플로 인스펙터 — 단계별 입력 · 중간 산출물 · 소요 시간 · 토큰 · 누락 점검 타임라인

실행: uv run streamlit run apps/unit-04/01_workflow_inspector.py
4가지 일상 워크플로를 골라 새 입력으로 실험합니다.
  ① 프롬프트 체이닝(04-01·02) ② 라우팅(04-03·04) ③ 병렬화 + 부분 재시도(04-05·06) ④ 평가자–최적화(04-09·10)
04강에서 만든 함수·스키마는 공용 모듈(langchain_lecture.workflow_lab)에서 이름 그대로 가져옵니다.
"""

import asyncio
import time
from typing import Dict, List, Literal, Optional

from openai import AsyncOpenAI, OpenAI
from pydantic import BaseModel, Field

from langchain_lecture import load_course_env
from langchain_lecture.workflow_lab import (
    MODEL, StepRecord, check_keywords, evaluate_draft, find_first_missing_step, generate_draft, step1_extract, usage_tuple, with_usage,
)

load_course_env()
client = OpenAI()


def make_step(no: int, name: str, output: str, ms: float, usage=(0, 0), keywords: List[str] = (), status: str = "ok", **meta) -> StepRecord:
    """단계 1개를 StepRecord로 기록합니다(키워드 생존 여부도 함께 점검)."""
    return StepRecord(step_no=no, step_name=name, status=status, output_text=output, duration_ms=ms,
                      input_tokens=usage[0], output_tokens=usage[1], keyword_hits=check_keywords(output, list(keywords)),
                      meta={k: str(v) for k, v in meta.items()})


def ask(instructions: str, text: str, temperature: float = 0.2):
    """지시문 + 입력으로 1회 호출하고 (답변, ms, (입력 토큰, 출력 토큰))을 돌려줍니다."""
    t0 = time.perf_counter()
    resp = client.responses.create(model=MODEL, instructions=instructions, input=text, reasoning={"effort": "none"}, temperature=temperature)
    return resp.output_text.strip(), round((time.perf_counter() - t0) * 1000, 1), usage_tuple(resp)


# ① 프롬프트 체이닝: 추출(JSON) → 정중한 공지 → (선택) 35자 단톡방 요약
def run_chaining(text: str, keywords: List[str], include_step3: bool = True) -> Dict:
    spec, ms1, u1 = step1_extract(text, client=client)
    steps = [make_step(1, "요구사항 추출 (responses.parse)", spec.model_dump_json(indent=2), ms1, (u1["input_tokens"], u1["output_tokens"]), keywords)]
    draft, ms2, u2 = ask("JSON 체크리스트의 모임명·참가비·우천 대안·할인 코드를 원문 그대로 담아 불릿 3개 이내 정중한 공지문을 써.", spec.model_dump_json())
    steps.append(make_step(2, "정중한 공지문 작성", draft, ms2, u2, keywords))
    if include_step3:
        short, ms3, u3 = ask("아래 공지문을 단톡방 상단 배너용 35자 이내 한 줄로 아주 짧게 줄여 줘.", draft)
        steps.append(make_step(3, "35자 단톡방 요약 (유실 테스트)", short, ms3, u3, keywords))
    first_missing = find_first_missing_step(steps, keywords)
    return {"steps": steps, "final_output": steps[-1].output_text, "summary": first_missing or "✅ 모든 단계에서 필수 토큰 유지"}


# ② 라우팅: 구조화 분류 → Python 필수 슬롯 계산 → 재질문 또는 전담 핸들러
class RouteExtraction(BaseModel):
    category: Literal["reservation_change", "group_seating", "receipt_parking", "menu_allergy_faq"]
    confidence: float = Field(ge=0.0, le=1.0)
    customer_name: Optional[str] = Field(default=None, description="예약자 성함. 없으면 null")
    visit_date: Optional[str] = Field(default=None, description="방문 날짜·요일. 없으면 null")
    current_time_slot: Optional[str] = Field(default=None, description="구체적 기존 예약 시각('오후 6시'). '저녁'만 있으면 null")
    party_size: Optional[str] = Field(default=None, description="방문 인원수. 없으면 null")
    payment_or_car_info: Optional[str] = Field(default=None, description="결제 수단 또는 차량 번호. 없으면 null")
    email: Optional[str] = Field(default=None, description="이메일 주소. 없으면 null")


REQUIRED_SLOTS = {  # 유형별 필수 슬롯 (필드명, 화면 표시 이름)
    "reservation_change": [("customer_name", "예약자 성함"), ("visit_date", "방문 날짜"), ("current_time_slot", "기존 예약 시간"), ("party_size", "인원")],
    "group_seating": [("visit_date", "방문 날짜"), ("party_size", "인원")],
    "receipt_parking": [("payment_or_car_info", "결제 수단 또는 차량 번호"), ("email", "이메일 주소")],
    "menu_allergy_faq": [],
}


def run_routing(text: str) -> Dict:
    t0 = time.perf_counter()
    parsed = client.responses.parse(model=MODEL, input=text, text_format=RouteExtraction, reasoning={"effort": "none"}, temperature=0.0,
                                    instructions="이탈리안 식당 '올리브 키친' 문의를 분류하고, 본문에 실제로 적힌 슬롯만 추출해. 없는 값은 반드시 null.")
    ext: RouteExtraction = parsed.output_parsed
    missing = [label for field, label in REQUIRED_SLOTS[ext.category] if not getattr(ext, field)]
    steps = [make_step(1, "구조화 분류 (Router)", ext.model_dump_json(indent=2), round((time.perf_counter() - t0) * 1000, 1),
                       usage_tuple(parsed), category=ext.category, missing=missing)]
    if missing:  # 필수 정보가 비면 처리하지 않고 빠진 항목만 되묻기
        reply, ms, u = ask(f"이미 받은 정보는 다시 묻지 말고 누락 항목({', '.join(missing)})만 정중히 2문장으로 요청해.", text)
        steps.append(make_step(2, "재질문 (clarification_branch)", reply, ms, u, status="warn"))
        path = "clarification_branch"
    else:
        reply, ms, u = ask(f"너는 올리브 키친 '{ext.category}' 전담 매니저야. '(시연용 모의 응답)' 표기와 함께 3줄 이내로 안내해. 실제 예약·문자·재발급이 접수되거나 실행되지 않았다고 명시해. 메뉴 DB가 없으니 알레르기 성분과 안전 여부를 단정하지 말고 직원 확인을 안내해.", text)
        steps.append(make_step(2, f"전담 핸들러 ({ext.category})", reply, ms, u))
        path = f"handler:{ext.category}"
    return {"steps": steps, "final_output": reply, "summary": f"🔀 분류={ext.category} | 실행 경로={path} | 누락={missing}"}


# ③ 병렬화 + 부분 재시도: 검토자 3명을 동시에 → 실패한 검토만 다시
REVIEWERS = {
    "route_time_check": "이동·관람 시간이 비현실적으로 짧은지만 검사해(서울→경주 2시간 10분 미만 등).",
    "budget_discount_check": "4인 총예산 240,000원 초과 여부와 '사전 예매 10% 할인' 언급 누락만 검사해.",
    "companion_readability_check": "실내 찻집 휴식(40분 이상) 누락과 '대박'·'무조건 강행군'·'!!' 같은 과장 표현만 검사해.",
}


async def _review(aclient: AsyncOpenAI, reviewer: str, draft: str, fail: bool) -> tuple:
    t0 = time.perf_counter()
    if fail:  # 장애 시뮬레이션
        await asyncio.sleep(0.1)
        raise RuntimeError(f"{reviewer} 일시 장애 (429)")
    resp = await aclient.responses.create(model=MODEL, instructions=REVIEWERS[reviewer] + " 문제를 2줄 이내로 적어.", input=draft, reasoning={"effort": "none"}, temperature=0.0)
    return resp.output_text.strip(), round((time.perf_counter() - t0) * 1000, 1), usage_tuple(resp)


async def _parallel_review(draft: str, fail_reviewer: Optional[str]) -> Dict:
    aclient, steps, t_all = AsyncOpenAI(), [], time.perf_counter()
    names = list(REVIEWERS)
    call_counts = dict.fromkeys(names, 0)

    async def review_once(name: str, fail: bool):
        call_counts[name] += 1
        return await _review(aclient, name, draft, fail)

    first = await asyncio.gather(*(review_once(n, n == fail_reviewer) for n in names), return_exceptions=True)
    failed = [n for n, r in zip(names, first) if isinstance(r, Exception)]
    retry = await asyncio.gather(*(review_once(n, False) for n in failed), return_exceptions=True)
    results = {**{n: r for n, r in zip(names, first) if n not in failed}, **dict(zip(failed, retry))}
    for no, n in enumerate(names, 1):
        res = results[n]
        if isinstance(res, Exception):
            steps.append(make_step(no, n, f"재시도 실패: {res}", 0, status="fail"))
        else:
            steps.append(make_step(no, n + (" (부분 재시도 복구)" if n in failed else ""), res[0], res[1], res[2], status="warn" if n in failed else "ok"))
    wall = round((time.perf_counter() - t_all) * 1000, 1)
    seq = sum(s.duration_ms for s in steps)
    result_ids = [name for name, result in results.items() if not isinstance(result, Exception)]
    return {"steps": steps, "call_counts": call_counts, "result_ids": result_ids,
            "final_output": f"병렬 실제 소요 {wall:.0f} ms (각 검토 시간 합계 {seq:.0f} ms)",
            "summary": f"⚡ 1차 실패={failed or '없음'} → 실패분만 재시도 | 동시 실행 벽시계 {wall:.0f} ms"}


def run_parallel_review(draft: str, fail_reviewer: Optional[str] = None) -> Dict:
    """Streamlit·노트북 어디서든 부를 수 있게 이벤트 루프 실행을 감쌉니다."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(_parallel_review(draft, fail_reviewer))
    import concurrent.futures  # 노트북처럼 이미 루프가 돌고 있으면 별도 스레드에서 실행
    with concurrent.futures.ThreadPoolExecutor(1) as pool:
        return pool.submit(asyncio.run, _parallel_review(draft, fail_reviewer)).result()


# ④ 평가자–최적화: 생성 → 평가(하드 규칙 + 루브릭) → 피드백 반영 재작성
def run_evaluator_optimizer(brief: str, keywords: List[str], min_chars: int = 70, max_chars: int = 200, max_iters: int = 3, force_weak_first: bool = True) -> Dict:
    from langchain_lecture.workflow_lab import validate_constraints
    validate_constraints(min_chars, max_chars, max_iters)
    gen, judge = with_usage(generate_draft), with_usage(evaluate_draft)
    steps, history, stop = [], [], "max_iters_reached"
    for attempt in range(1, max_iters + 1):
        t0 = time.perf_counter()
        draft, gi, go = gen(brief, history, force_weak_first=force_weak_first)
        steps.append(make_step(len(steps) + 1, f"시도 {attempt} · 생성자", draft, round((time.perf_counter() - t0) * 1000, 1), (gi, go), keywords))
        t1 = time.perf_counter()
        verdict, ei, eo = judge(draft, keywords, min_chars, max_chars)
        steps.append(make_step(len(steps) + 1, f"시도 {attempt} · 평가자", verdict.specific_feedback, round((time.perf_counter() - t1) * 1000, 1), (ei, eo),
                               status="ok" if verdict.passed else "fail", score=verdict.score, passed=verdict.passed))
        if verdict.passed:
            stop = "pass_first_try" if attempt == 1 else "pass_after_revision"
            break
        history.append(f"[시도 {attempt} · {verdict.score}점] 초안: {draft}\n피드백: {verdict.specific_feedback}")
    return {"steps": steps, "final_output": steps[-2].output_text, "summary": f"🏁 stop_reason={stop} ({len(steps) // 2}/{max_iters}회)"}


PRESETS = {
    "① 프롬프트 체이닝": ("이번 주말 '서울숲 SPRING 피크닉' 공지문을 써 주세요. 참가비 25,000원, '우천 시 야외 피크닉 취소 후 실내 볼링장 전환', 할인 코드 SPRING10 필수.",
                     "SPRING, 25,000원, SPRING10, 볼링장"),
    "② 라우팅": ("이번 주 토요일 저녁에 예약 시간 바꾸고 싶어요.", ""),
    "③ 병렬화 + 부분 재시도": ("경주 당일치기 대박 코스!! 9시 서울역 출발 9시 40분 불국사 도착, 쉬는 시간 없이 무조건 강행군, 4인 예산 380,000원!!", ""),
    "④ 평가자–최적화": ("캠핑용 접이식 우드 테이블 당근마켓 판매글을 불릿(-) 형식으로 써 주세요. 필수: 45,000원, 합정역, 스크래치", "45,000원, 합정역, 스크래치"),
}


# 각 패턴의 두 번째 예시도 같은 함수로 한 건씩 실행합니다.
ALTERNATIVES = {
    "① 프롬프트 체이닝": ("북촌 AUTUMN 독서 모임 회원들에게 참가비 15,000원, 신규 할인코드 AUTUMN5, 우천 시 한옥 마당 대신 실내 북카페 전환 안내를 공지해 주세요.",
                     "AUTUMN, 15,000원, AUTUMN5, 북카페"),
    "② 라우팅": ("김민지 이름으로 이번 주 토요일 오후 6시 4명 예약했는데 7시로 변경하고 싶어요.", ""),
    "③ 병렬화 + 부분 재시도": ("경주 여행은 서울역 9시 출발, 경주역 11시 20분 도착입니다. 불국사 관람 1시간 후 황리단길까지 30분 이동하고 오후에 실내 찻집에서 50분 쉽니다. 4인 총예산 230,000원, 사전 예매 10% 할인입니다.", ""),
    "④ 평가자–최적화": ("수요일 저녁 여의나루역 러닝 모임 공지를 불릿(-)으로 써 주세요. 참가비는 무료이고 러닝화와 생수를 준비하세요.", "여의나루역, 무료, 러닝화, 생수"),
}


def select_example(pattern: str):
    import streamlit as st

    choices = {"기본 예시": PRESETS[pattern], "비교 예시": ALTERNATIVES[pattern]}
    choice = st.selectbox("입력 예시", list(choices), key="example", help="선택한 문장을 직접 고칠 수 있습니다. 실행 버튼을 눌러야 모델을 호출합니다.")
    return choices[choice]


def main() -> None:
    import streamlit as st

    st.set_page_config(page_title="Unit 04 워크플로 인스펙터", page_icon="🧭", layout="wide")
    st.title("🧭 Unit 04 · 일상 워크플로 인스펙터")
    pattern = st.radio("워크플로 패턴", list(PRESETS), horizontal=True)
    memo, tokens = select_example(pattern)
    text = st.text_area("입력", value=memo, height=90)
    keywords = [k.strip() for k in st.text_input("추적할 필수 토큰(쉼표 구분)", value=tokens).split(",") if k.strip()]
    option = None
    if pattern.startswith("①"):
        option = st.checkbox("3단계(35자 요약) 포함", value=True)
    elif pattern.startswith("③"):
        option = st.selectbox("1차에 일부러 실패시킬 검토자", ["(없음)", *REVIEWERS])
    inputs = (pattern, text, keywords, option)
    if st.button("▶ 실행", type="primary"):
        with st.spinner("단계별로 실행 중..."):
            if pattern.startswith("①"):
                st.session_state.result = run_chaining(text, keywords, include_step3=option)
            elif pattern.startswith("②"):
                st.session_state.result = run_routing(text)
            elif pattern.startswith("③"):
                st.session_state.result = run_parallel_review(text, None if option == "(없음)" else option)
            else:
                st.session_state.result = run_evaluator_optimizer(text, keywords)
            st.session_state.last_inputs = inputs
    if st.session_state.get("last_inputs") != inputs:
        return
    result = st.session_state.get("result")
    if not result:
        return
    steps = result["steps"]
    st.success(result["summary"])
    if "call_counts" in result:
        st.write("검토자별 호출 횟수", result["call_counts"])
        st.write("최종 성공 결과 ID", result["result_ids"])
    c1, c2, c3 = st.columns(3)
    c1.metric("LLM 호출 단계", f"{len(steps)}단계")
    c2.metric("단계 시간 합계", f"{sum(s.duration_ms for s in steps):.0f} ms")
    c3.metric("토큰 (입력 / 출력)", f"{sum(s.input_tokens for s in steps)} / {sum(s.output_tokens for s in steps)}")
    for s in steps:
        icon = {"ok": "✅", "warn": "⚠️", "fail": "❌"}.get(s.status, "•")
        with st.expander(f"{icon} Step {s.step_no} · {s.step_name} ({s.duration_ms:.0f} ms · {s.input_tokens}/{s.output_tokens} tok)", expanded=True):
            if s.keyword_hits:
                st.markdown(" ".join(f"{'🟢' if ok else '🔴'} `{kw}`" for kw, ok in s.keyword_hits.items()))
            if s.meta:
                st.caption(f"메타: {s.meta}")
            st.code(s.output_text, language=None)
    st.subheader("🏁 최종 결과")
    st.markdown(result["final_output"])


if __name__ == "__main__":
    main()
