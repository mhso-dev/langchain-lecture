"""Unit 03 · 12b 실습 — LangExtract 근거 형광펜 검수기 (추출값이 원문 몇 번째 글자에서 왔는가?).

실행 (저장소 루트에서): uv run streamlit run apps/unit-03/02_langextract_span_highlighter.py
- 첫 화면은 data/eval/unit03_langextract_fixture.json(저장된 함정 결과)으로 바로 뜹니다 ($0, 키 불필요).
- OPENAI_API_KEY가 있으면 [🔍 실시간 LLM 추출 실행] 버튼을 눌렀을 때만 gpt-6-luna를 부릅니다.
"""

import html
import json
import os

import pandas as pd
import streamlit as st

from langchain_lecture import get_data_dir, load_course_env

load_course_env()  # .env 파일의 OPENAI_API_KEY를 불러옵니다.
st.set_page_config(page_title="Unit 03 · 근거 형광펜 검수기", page_icon="🖍️", layout="wide")
FIXTURE_PATH = get_data_dir() / "eval" / "unit03_langextract_fixture.json"
CUSTOM = "직접 입력"
COLORS = {"✅ 완전 일치": "#bbf7d0", "⚠️ 부분·퍼지 정렬": "#fde68a"}
COLUMNS = ["추출 클래스", "추출 문자열", "역할", "원문 위치 [start:end]", "원문 글자", "정렬 배지"]


@st.cache_data
def load_fixture() -> dict:
    """① 저장된 fixture(약관 원문 · 정답 구간 · 정렬 결과 · few-shot 예시)를 한 번만 읽습니다."""
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def span_of(ext: dict) -> tuple[int, int] | None:
    span = ext.get("char_interval") or {}
    return None if span.get("start_pos") is None else (span["start_pos"], span["end_pos"])


def badge_of(ext: dict, text: str) -> str:
    """② 노트북 audit_span과 같은 3분류: 원문 글자를 직접 잘라 추출 문자열과 비교합니다."""
    span = span_of(ext)
    if span is None:
        return "❌ 정렬 실패(환각 의심)"
    return "✅ 완전 일치" if text[span[0]:span[1]] == ext["extraction_text"] else "⚠️ 부분·퍼지 정렬"


def highlight_html(text: str, extractions: list[dict]) -> str:
    """③ 정렬된 구간만 형광펜으로 칠합니다. 정렬 실패(None)는 칠할 자리가 없습니다."""
    aligned = sorted((e for e in extractions if span_of(e)), key=lambda e: span_of(e))
    out, cursor = [], 0
    for ext in aligned:
        start, end = span_of(ext)
        if start < cursor:  # 겹치는 구간은 앞의 것만 칠합니다.
            continue
        role = (ext.get("attributes") or {}).get("역할", "")
        tip = html.escape(f"{ext['extraction_class']} · {role} [{start}:{end}]")
        color = COLORS[badge_of(ext, text)]
        out += [html.escape(text[cursor:start]),
                f'<mark title="{tip}" style="background:{color};padding:1px 3px;border-radius:4px">{html.escape(text[start:end])}</mark>']
        cursor = end
    out.append(html.escape(text[cursor:]))
    return f'<div style="line-height:2.1;font-size:1.05rem">{"".join(out)}</div>'


def run_live(text: str, fixture: dict) -> list[dict]:
    """④ 버튼을 눌렀을 때만 gpt-6-luna로 추출합니다 (langextract도 이때 불러옵니다)."""
    import langextract as lx
    from langextract import data_lib

    examples = [lx.data.ExampleData(text=ex["text"], extractions=[
        lx.data.Extraction(e["extraction_class"], e["extraction_text"], attributes=e["attributes"])
        for e in ex["extractions"]]) for ex in fixture["examples"]]
    doc = lx.extract(text, prompt_description=fixture["prompt_description"], examples=examples,
                     model_id="gpt-6-luna", api_key=os.environ["OPENAI_API_KEY"],
                     language_model_params={"reasoning_effort": "none"},
                     fence_output=True, use_schema_constraints=False, show_progress=False)
    return data_lib.annotated_document_to_dict(doc)["extractions"]


def missing_gold(gold: list[dict], extractions: list[dict]) -> list[dict]:
    """⑤ 정답 구간과 겹치고 역할까지 맞힌 추출이 없으면 '누락'으로 봅니다 (정렬 ≠ 의미)."""
    def covered(g: dict, e: dict) -> bool:
        span = span_of(e)
        role_ok = (e.get("attributes") or {}).get("역할") == g["역할"]
        return bool(span) and span[0] < g["pos"][1] and g["pos"][0] < span[1] and role_ok
    return [g for g in gold if not any(covered(g, e) for e in extractions)]


fixture = load_fixture()
titles = {doc["title"]: key for key, doc in fixture["documents"].items()}
st.title("🖍️ 근거 형광펜 검수기 — 추출값이 원문 몇 번째 글자에서 왔나?")
st.caption("첫 화면은 저장된 fixture 재생입니다($0). 재생 결과는 LLM 추출 성공의 증거가 아닙니다.")
left, right = st.columns([1.1, 1])

with left:
    choice = st.radio("약관 원문", [*titles, CUSTOM], horizontal=True)
    if choice == CUSTOM:
        text = st.text_area("검수할 약관 문장", "중도해지 수수료는 원금의 0.3%이며, 해지 신청은 영업일 기준 3일 이내 처리됩니다.")
        gold, saved = [], []
    else:
        doc = fixture["documents"][titles[choice]]
        text, gold, saved = doc["text"], doc["gold"], doc["extractions"]
    has_key = bool(os.environ.get("OPENAI_API_KEY"))
    live_key = f"live::{text}"
    if st.button("🔍 실시간 LLM 추출 실행", type="primary", disabled=not has_key):
        with st.spinner("gpt-6-luna로 추출하고 원문 구간에 정렬하는 중..."):
            st.session_state[live_key] = run_live(text, fixture)
    extractions = st.session_state.get(live_key, saved)
    st.markdown(highlight_html(text, extractions), unsafe_allow_html=True)
    if not has_key:
        st.info("OPENAI_API_KEY가 없어 저장된 fixture 재생 모드로만 동작합니다.")

with right:
    st.subheader("추출 결과 검수 표 · " + ("실시간 LLM" if live_key in st.session_state else "저장된 fixture"))
    rows = [{"추출 클래스": e["extraction_class"], "추출 문자열": e["extraction_text"],
             "역할": (e.get("attributes") or {}).get("역할", ""),
             "원문 위치 [start:end]": f"[{span_of(e)[0]}:{span_of(e)[1]}]" if span_of(e) else "None",
             "원문 글자": text[span_of(e)[0]:span_of(e)[1]] if span_of(e) else "—",
             "정렬 배지": badge_of(e, text)} for e in extractions]
    st.dataframe(pd.DataFrame(rows, columns=COLUMNS), hide_index=True, width="stretch")
    badges = [r["정렬 배지"][0] for r in rows]
    c1, c2, c3 = st.columns(3)
    c1.metric("✅ 완전 일치", badges.count("✅"))
    c2.metric("⚠️ 부분·퍼지", badges.count("⚠"))
    c3.metric("❌ 정렬 실패", badges.count("❌"))
    if gold:
        missing = missing_gold(gold, extractions)
        if missing:
            st.warning("누락되었거나 역할이 틀린 정답 구간: " + ", ".join(f"{g['역할']} '{g['text']}' {g['pos']}" for g in missing))
        else:
            st.success("모든 정답 구간을 올바른 역할로 찾았습니다.")
