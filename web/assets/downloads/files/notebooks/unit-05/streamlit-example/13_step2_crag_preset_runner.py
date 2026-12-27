"""Unit 05-13 Step 2: 실제 CRAG 그래프 연결 + 3종 대표 시나리오 프리셋 시연기

실행: uv run streamlit run notebooks/unit-05/streamlit-example/13_step2_crag_preset_runner.py
노트북(chroma_u05_13)과 충돌하지 않도록 격리 폴더(chroma_u05_step_app)로 실제 6노드 CRAG 그래프를 구동합니다.
"""

import html as html_lib

import streamlit as st

from langchain_lecture import load_course_env
from langchain_lecture.nb_helpers import load_course_app

load_course_env()
u05_app = load_course_app("unit-05")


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
    st.set_page_config(page_title="Unit 05-13 Step 2 · CRAG 프리셋 시연기", page_icon="🧭", layout="wide")

    @st.cache_resource(show_spinner="격리 색인(chroma_u05_step_app)과 CRAG 그래프를 준비하는 중...")
    def get_step2_graph():
        return u05_app.build_crag_graph(persist_name="chroma_u05_step_app")

    graph = get_step2_graph()
    st.title("🧭 Step 2 · 프레시마켓 CRAG 3종 프리셋 실시간 시연기")

    with st.sidebar:
        max_retries = st.slider("최대 재검색 횟수 (max_retries)", 0, 2, 1, key="max_retries")
        render_mermaid_diagram(graph.get_graph().draw_mermaid())

    for col, sc in zip(st.columns(3), u05_app.PRESET_SCENARIOS):
        with col.container(border=True):
            st.markdown(f"**{sc['badge']}**")
            st.caption(sc["question"])
            st.code(sc["expected_path"], language=None)
            if st.button("이 질문으로 실행", key=sc["id"], width="stretch"):
                with st.spinner("검색 → 판정 → (재작성) → 생성/보류 실행 중..."):
                    st.session_state["last_result"] = u05_app.run_crag_question(
                        graph, sc["question"], max_retries=max_retries
                    )

    res = st.session_state.get("last_result")
    if not res:
        return

    left, right = st.columns([1.15, 1.0], gap="large")
    with left:
        st.markdown(f"**질문** · {res['question']}")
        body_text, cand_footer = u05_app.split_answer_and_candidates(res["answer"])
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
