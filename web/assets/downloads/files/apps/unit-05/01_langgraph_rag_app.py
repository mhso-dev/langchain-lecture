"""Unit 05 완성 앱: 프레시마켓 LangGraph 자기교정 RAG(CRAG) — 경로와 근거가 보이는 챗봇

실행: uv run streamlit run apps/unit-05/01_langgraph_rag_app.py
- 그래프는 05-12에서 완성한 6노드 CRAG를 공용 모듈(crag_lab.build_crag_graph)에서 가져옵니다(앱은 화면만 담당).
- 🧵 thread_id 세션: 질문(턴)마다 체크포인트를 저장해 두고, 사이드바에서 이전 턴 결과를 다시 열어 볼 수 있습니다(05-07 복습).
"""

import html as html_lib
import re
from typing import Any, Dict, List, Optional, Tuple

from langchain_lecture import load_course_env
from langchain_lecture.crag_lab import build_crag_graph as _build_crag, run_crag
from langchain_lecture.rag_baseline import get_manual_vectorstore

load_course_env()

PRESET_SCENARIOS: List[Dict[str, str]] = [
    {"id": "scenario_1_direct", "badge": "✅ ① 첫 검색 즉시 성공",
     "question": "2026년 10월에 주문한 프레시패스 P100 일반 상품의 단순 변심 반품 신청 기한은 며칠 이내인가요?",
     "expected_path": "analyze_target → retrieve → grade_docs → generate"},
    {"id": "scenario_2_rewrite", "badge": "🔄 ② 재검색 후 성공",
     "question": "P형 최신 새벽배송으로 받은 냉동 밀키트를 현관 밖에 반나절 놔둬서 다 녹았는데 공짜로 환불해 주나요?",
     "expected_path": "analyze_target → retrieve → grade_docs → rewrite_query → retrieve → grade_docs → generate"},
    {"id": "scenario_3_abstain", "badge": "🛡️ ③ 재검색 후 최종 보류",
     "question": "프레시마켓 전용 스마트 냉장고 자동 재주문 앱의 iOS 최소 지원 버전과 월 구독료는 얼마인가요?",
     "expected_path": "analyze_target → retrieve → grade_docs → rewrite_query → retrieve → grade_docs → abstain_response"},
]


def build_crag_graph(persist_name: str = "chroma_u05_app", checkpointer: Any = None):
    """격리 Chroma 폴더(persist_name)로 05-12 완성형 CRAG 그래프를 만듭니다."""
    vectorstore = get_manual_vectorstore(persist_name=persist_name)
    return _build_crag(vectorstore, variant="u05_12", checkpointer=checkpointer)


def run_crag_question(graph: Any, question: str, max_retries: int = 1, thread_id: Optional[str] = None) -> Dict[str, Any]:
    """질문 1개를 실행합니다. thread_id를 주면 그 대화방(체크포인트 슬롯)에 결과 상태가 저장됩니다."""
    config = {"configurable": {"thread_id": thread_id}} if thread_id else None
    return run_crag(graph, question, max_retries=max_retries, config=config)


def split_answer_and_candidates(answer: str) -> Tuple[str, str]:
    """답변 본문(주장별 직접 인용)과 뒤에 덧붙인 채택 문단 후보 목록('검증된 출처:')을 분리합니다."""
    body, sep, tail = answer.partition("검증된 출처:")
    return body.strip(), (f"검증된 출처:{tail}" if sep else "")


def has_claim_citations(
    answer: str, claim_pages: List[Tuple[str, int]], *, source_file: Optional[str] = None,
) -> bool:
    """후보 꼬리표('검증된 출처:')는 제외하고, 본문 속 각 주장 키워드가 기대 쪽수 인용과 직접 연결됐는지 검사합니다."""
    body, _ = split_answer_and_candidates(answer)
    found = set()
    citation = re.compile(r"\[([^|\[\]\n]+)\|[^\[\]\n]+?\|\s*(\d+)쪽\]")
    for line in body.splitlines():
        start = 0
        for match in citation.finditer(line):
            claim = line[start:match.start()]
            page = int(match.group(2))
            # 한 인용 앞에 서로 다른 쪽을 요구하는 주장이 섞여 있으면 연결을 확정하지 않습니다.
            mentions = [(word, p) for word, p in claim_pages if all(term in claim for term in word.split())]
            if (source_file is None or match.group(1).strip() == source_file) and all(p == page for _, p in mentions):
                found.update(mentions)
            start = match.end()
    return all(pair in found for pair in claim_pages)



NODE_COLORS = {"analyze_target": "#0E7490", "retrieve": "#1D4ED8", "grade_docs": "#6D28D9",
               "rewrite_query": "#B45309", "generate": "#047857", "abstain_response": "#B91C1C"}


def _render_path_badges(visited_nodes: List[str]) -> str:
    """방문 노드 목록을 색깔 배지 + 화살표 HTML로 바꿉니다."""
    badges = [f"<span style='padding:4px 10px;border-radius:999px;border:1px solid {NODE_COLORS.get(n, '#334155')};"
              f"color:{NODE_COLORS.get(n, '#334155')};font-family:monospace;font-weight:700'>{n}</span>" for n in visited_nodes]
    return "<div style='line-height:2.2'>" + " → ".join(badges) + "</div>"


def _render_mermaid_diagram(st: Any, mermaid_code: str, height: int = 380) -> None:
    """사이드바에 Mermaid SVG 그래프를 직접 렌더링하고 원본 코드 폴백 익스팬더를 함께 제공합니다."""
    escaped = html_lib.escape(mermaid_code)
    st.iframe(
        f"""<div class="mermaid" style="background:#fff;padding:8px;border-radius:8px;">{escaped}</div>
        <script type="module">
          import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
          mermaid.initialize({{ startOnLoad: false, theme: "default" }});
          await mermaid.run();
        </script>""",
        height=height,
    )
    with st.expander("원본 Mermaid 코드 보기", expanded=False):
        st.code(mermaid_code, language="mermaid")


def render_app() -> None:
    import streamlit as st
    from langgraph.checkpoint.memory import InMemorySaver

    st.set_page_config(page_title="Unit 05 · LangGraph CRAG 경로 검증기", page_icon="🧭", layout="wide")

    @st.cache_resource(scope="session", show_spinner="Chroma 색인(chroma_u05_app)과 LangGraph를 준비하는 중...")
    def get_graph():
        return build_crag_graph(checkpointer=InMemorySaver())  # 턴마다 상태를 저장하는 체크포인터

    graph = get_graph()
    st.title("🧭 프레시마켓 LangGraph 검색 교정 RAG(CRAG) 경로 검증기")

    with st.sidebar:
        max_retries = st.slider("최대 재검색 횟수 (max_retries)", 0, 2, 1)
        session_id = st.text_input("🧵 세션 ID (thread_id 앞부분)", value="student-01")
        if st.session_state.get("active_session") != session_id:
            st.session_state.pop("last_result", None)
            st.session_state["active_session"] = session_id
        turns = st.session_state.setdefault("turns", {}).setdefault(session_id, [])
        st.caption(f"이 세션에 저장된 턴: {len(turns)}개 — 눌러서 다시 열기")
        for i, (tid, q) in enumerate(turns, 1):
            if st.button(f"↩️ {i}턴 · {q[:16]}…", key=f"open-{tid}", width="stretch"):
                st.session_state.last_result = graph.get_state({"configurable": {"thread_id": tid}}).values
        _render_mermaid_diagram(st, graph.get_graph().draw_mermaid())

    def ask(question: str) -> None:
        thread_id = f"{session_id}:{len(turns) + 1}"  # 질문(턴)마다 별도 체크포인트 슬롯에 저장
        with st.spinner("검색 → 판정 → (재작성) → 생성/보류 실행 중..."):
            st.session_state.last_result = run_crag_question(graph, question, max_retries, thread_id=thread_id)
        turns.append((thread_id, question))

    for col, sc in zip(st.columns(3), PRESET_SCENARIOS):
        with col.container(border=True):
            st.markdown(f"**{sc['badge']}**")
            st.caption(sc["question"])
            st.code(sc["expected_path"], language=None)
            if st.button("이 질문으로 실행", key=sc["id"], width="stretch"):
                ask(sc["question"])
    if user_q := st.chat_input("프레시마켓 P100 / B200 이용가이드에 대해 질문해 보세요"):
        ask(user_q)

    res = st.session_state.get("last_result")
    if not res:
        return
    left, right = st.columns([1.15, 1.0], gap="large")
    with left:
        st.markdown(f"**질문** · {res['question']}")
        body_text, cand_footer = split_answer_and_candidates(res["answer"])
        (st.success if res["outcome"] == "generated" else st.warning)(body_text)
        if cand_footer:
            st.caption(f"📎 채택 후보 문단 목록 ({cand_footer})")
        m1, m2, m3 = st.columns(3)
        m1.metric("대상 등급", res["target_model"])
        m2.metric("적용 판본", res["target_version"])
        m3.metric("재검색 횟수", f"{res['retry_count']}회")
        if res["retry_count"]:
            st.info(f"재작성 검색어: `{res['search_query']}`")
            st.caption(f"재작성 전략: {res.get('rewrite_strategy', '')}")
    with right:
        st.markdown("#### 🧭 실제 거친 노드 경로")
        st.markdown(_render_path_badges(res["visited_nodes"]), unsafe_allow_html=True)
        st.markdown("#### 📚 채택된 근거 문단")
        for d in res["filtered_docs"]:
            m = d.metadata
            with st.expander(f"✅ {m.get('source_file')} | {m.get('product_model')} {m.get('version')} | {m.get('page_num')}쪽"):
                st.write(d.page_content.strip())
        with st.expander("📋 라운드별 채택/탈락 사유 (grade_logs)", expanded=True):
            for log in res["grade_logs"]:
                st.markdown(f"- **R{log['attempt']} {'✅ PASS' if log['passed'] else '❌ FAIL'}** "
                            f"{log['product_model']} {log['version']} {log['page_num']}쪽 — {log['reason']}")


if __name__ == "__main__":
    render_app()
