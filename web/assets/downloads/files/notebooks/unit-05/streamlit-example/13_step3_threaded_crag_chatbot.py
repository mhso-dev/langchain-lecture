"""Unit 05-13 Step 3: thread_id 체크포인터 이력 + 자유 질문 + 주장별 인용 검사 완성 앱

실행: uv run streamlit run notebooks/unit-05/streamlit-example/13_step3_threaded_crag_chatbot.py
InMemorySaver 기반 턴별 체크포인트(student-01:1, student-01:2...) 복원과 자유 질문 · 주장별 쪽수 인용 검사를 통합합니다.
"""

import html as html_lib
import re
from typing import List, Tuple

from langgraph.checkpoint.memory import InMemorySaver
import streamlit as st

from langchain_lecture import load_course_env
from langchain_lecture.nb_helpers import load_course_app

load_course_env()
u05_app = load_course_app("unit-05")
INLINE_CITE_RE = re.compile(r"\[[^|\[\]\n]+\|[^\[\]\n]+?\|\s*\d+쪽\]")


def _parse_claim_pairs(spec: str) -> List[Tuple[str, int]]:
    """'보냉백:1, 보증 1년:2' 형식 문자열을 [('보냉백', 1), ('보증 1년', 2)]로 파싱합니다."""
    pairs: List[Tuple[str, int]] = []
    for chunk in spec.split(","):
        if ":" in chunk:
            word, page_s = chunk.rsplit(":", 1)
            if word.strip() and page_s.strip().isdigit():
                pairs.append((word.strip(), int(page_s.strip())))
    return pairs


def render_mermaid_diagram(mermaid_code: str, height: int = 380) -> None:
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


def main() -> None:
    st.set_page_config(page_title="Unit 05-13 Step 3 · 세션 이력 CRAG 챗봇", page_icon="🧭", layout="wide")

    @st.cache_resource(scope="session", show_spinner="격리 색인(chroma_u05_step_app)과 체크포인터 CRAG 그래프를 준비하는 중...")
    def get_step3_graph():
        return u05_app.build_crag_graph(persist_name="chroma_u05_step_app", checkpointer=InMemorySaver())

    graph = get_step3_graph()
    st.title("🧭 Step 3 · thread_id 세션 이력 + 주장별 인용 검증 CRAG 챗봇")

    with st.sidebar:
        max_retries = st.slider("최대 재검색 횟수 (max_retries)", 0, 2, 1, key="max_retries")
        session_id = st.text_input("🧵 세션 ID (thread_id 앞부분)", value="student-01", key="session_id")
        claim_spec = st.text_input("🔎 주장별 쪽수 검사 (예: 보냉백:1, 보증 1년:2)", value="", key="claim_spec")

    if st.session_state.get("active_session") != session_id:
        st.session_state.pop("last_result", None)
        st.session_state["active_session"] = session_id
    turns = st.session_state.setdefault("turns", {}).setdefault(session_id, [])

    def ask(question: str) -> None:
        thread_id = f"{session_id}:{len(turns) + 1}"
        with st.spinner("검색 → 판정 → (재작성) → 생성/보류 실행 중..."):
            st.session_state["last_result"] = u05_app.run_crag_question(
                graph, question, max_retries=max_retries, thread_id=thread_id
            )
        turns.append((thread_id, question))

    for col, sc in zip(st.columns(3), u05_app.PRESET_SCENARIOS):
        with col.container(border=True):
            st.markdown(f"**{sc['badge']}**")
            st.caption(sc["question"])
            st.code(sc["expected_path"], language=None)
            if st.button("이 질문으로 실행", key=sc["id"], width="stretch"):
                ask(sc["question"])

    if user_q := st.chat_input("프레시마켓 P100 / B200 이용가이드에 대해 질문해 보세요", key="free_question"):
        ask(user_q)

    with st.sidebar:
        st.caption(f"이 세션에 저장된 턴: {len(turns)}개 — 눌러서 다시 열기")
        for i, (tid, q) in enumerate(turns, 1):
            if st.button(f"↩️ {i}턴 · {q[:16]}…", key=f"open-{tid}", width="stretch"):
                st.session_state["last_result"] = graph.get_state({"configurable": {"thread_id": tid}}).values
        render_mermaid_diagram(graph.get_graph().draw_mermaid())

    res = st.session_state.get("last_result")
    if not res:
        return

    left, right = st.columns([1.15, 1.0], gap="large")
    with left:
        st.markdown(f"**질문** · {res['question']}")
        body_text, cand_footer = u05_app.split_answer_and_candidates(res["answer"])
        (st.success if res["outcome"] == "generated" else st.warning)(body_text)
        if res["outcome"] == "generated":
            inline_cites = INLINE_CITE_RE.findall(body_text)
            st.caption(f"🔎 본문 직접 인용 태그: {len(inline_cites)}개 | {cand_footer}")
            if pairs := _parse_claim_pairs(claim_spec):
                ok = u05_app.has_claim_citations(res["answer"], pairs)
                st.caption(f"{'✅ 주장별 쪽수 인용 일치' if ok else '⚠️ 주장별 쪽수 인용 미충족'}: {pairs}")
        m1, m2, m3 = st.columns(3)
        m1.metric("대상 등급", res["target_model"])
        m2.metric("적용 판본", res["target_version"])
        m3.metric("재검색 횟수", f"{res['retry_count']}회")
        if res["retry_count"]:
            st.info(f"재작성 검색어: `{res['search_query']}`")
            st.caption(f"재작성 전략: {res.get('rewrite_strategy', '')}")
    with right:
        st.markdown("#### 🧭 실제 거친 노드 경로")
        st.markdown(u05_app._render_path_badges(res["visited_nodes"]), unsafe_allow_html=True)
        st.markdown("#### 📚 채택된 근거 문단")
        for d in res["filtered_docs"]:
            m = d.metadata
            with st.expander(f"✅ {m.get('source_file')} | {m.get('product_model')} {m.get('version')} | {m.get('page_num')}쪽"):
                st.write(d.page_content.strip())
        with st.expander("📋 라운드별 채택/탈락 사유 (grade_logs)", expanded=True):
            for log in res["grade_logs"]:
                mark = "✅ PASS" if log["passed"] else "❌ FAIL"
                st.markdown(f"- **R{log['attempt']} {mark}** {log['product_model']} {log['version']} {log['page_num']}쪽 — {log['reason']}")


if __name__ == "__main__":
    main()
