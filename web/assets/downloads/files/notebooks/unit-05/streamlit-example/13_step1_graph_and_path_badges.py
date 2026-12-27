"""Unit 05-13 Step 1 ($0 UI 골격): CRAG Mermaid 그래프 구조도 & 경로 배지 뷰어

실행: uv run streamlit run notebooks/unit-05/streamlit-example/13_step1_graph_and_path_badges.py
API 호출 없이 사이드바 Mermaid 구조도와 3대 분기 경로 배지 · grade_logs 카드 시각화를 먼저 확인합니다.
"""

import html as html_lib
from typing import Any, Dict, List

import streamlit as st

from langchain_lecture.crag_lab import CRAGChains, build_crag_graph

NODE_COLORS = {
    "analyze_target": "#0E7490",
    "retrieve": "#1D4ED8",
    "grade_docs": "#6D28D9",
    "rewrite_query": "#B45309",
    "generate": "#047857",
    "abstain_response": "#B91C1C",
}

SAMPLE_ROUTES: Dict[str, Dict[str, Any]] = {
    "① 즉시 생성 (Direct)": {
        "question": "2026년 10월에 주문한 프레시패스 P100 일반 상품의 단순 변심 반품 신청 기한은 며칠 이내인가요?",
        "outcome": "generated",
        "answer": "단순 변심 반품 신청 기한은 상품 수령일로부터 14일 이내입니다. [freshmarket_p100_guide_v2.pdf | 모델=P100 | 판본=v2.0 | 1쪽]",
        "target_model": "P100",
        "target_version": "v2.0",
        "retry_count": 0,
        "search_query": "2026년 10월에 주문한 프레시패스 P100 일반 상품의 단순 변심 반품 신청 기한은 며칠 이내인가요?",
        "visited_nodes": ["analyze_target", "retrieve", "grade_docs", "generate"],
        "grade_logs": [
            {"attempt": 1, "passed": True, "product_model": "P100", "version": "v2.0", "page_num": 1,
             "reason": "2026-09-01 이후 주문분 단순 변심 반품 신청 기한 14일 직접 명시"},
        ],
    },
    "② 질의 재작성 구출 (Rewrite)": {
        "question": "P형 최신 새벽배송으로 받은 냉동 밀키트를 현관 밖에 반나절 놔둬서 다 녹았는데 공짜로 환불해 주나요?",
        "outcome": "generated",
        "answer": "수령 알림 후 6시간 이상 상온 방치로 해동된 경우 무상 반품 대상에서 제외됩니다. [freshmarket_p100_guide_v2.pdf | 모델=P100 | 판본=v2.0 | 3쪽]",
        "target_model": "P100",
        "target_version": "v2.0",
        "retry_count": 1,
        "search_query": "P형 최신 새벽배송 냉동 밀키트 상온 방치 해동 시 무상 반품 가능 여부",
        "visited_nodes": ["analyze_target", "retrieve", "grade_docs", "rewrite_query", "retrieve", "grade_docs", "generate"],
        "grade_logs": [
            {"attempt": 1, "passed": False, "product_model": "P100", "version": "v1.0", "page_num": 1,
             "reason": "판본 불일치 (요구=v2.0, 문단=v1.0)"},
            {"attempt": 2, "passed": True, "product_model": "P100", "version": "v2.0", "page_num": 3,
             "reason": "수령 알림 후 6시간 이상 상온 방치 해동 시 무상 반품 제외 조항 명시"},
        ],
    },
    "③ 최종 안전 보류 (Abstain)": {
        "question": "프레시마켓 전용 스마트 냉장고 자동 재주문 앱의 iOS 최소 지원 버전과 월 구독료는 얼마인가요?",
        "outcome": "abstained",
        "answer": "제공된 문서(ANY · v2.0 기준)에서 충분한 직접 근거를 확인할 수 없어 답변을 보류합니다. (미확보 항목: ['iOS 최소 지원 버전', '월 구독료'])",
        "target_model": "ANY",
        "target_version": "v2.0",
        "retry_count": 1,
        "search_query": "프레시마켓 스마트 냉장고 자동 재주문 앱 iOS 최소 지원 버전 및 월 구독료 (ANY, v2.0)",
        "visited_nodes": ["analyze_target", "retrieve", "grade_docs", "rewrite_query", "retrieve", "grade_docs", "abstain_response"],
        "grade_logs": [
            {"attempt": 1, "passed": False, "product_model": "P100", "version": "v2.0", "page_num": 1,
             "reason": "문단에 스마트 냉장고 앱 iOS 지원 버전·월 구독료 언급 없음"},
            {"attempt": 2, "passed": False, "product_model": "B200", "version": "v2.0", "page_num": 1,
             "reason": "재검색 문단에도 스마트 냉장고 앱 관련 정보 없음"},
        ],
    },
}


def render_path_badges(visited_nodes: List[str]) -> str:
    """방문 노드 목록을 색상 알약 배지 + 화살표 HTML 문자열로 변환합니다."""
    badges = [
        f"<span style='padding:4px 10px;border-radius:999px;border:1px solid {NODE_COLORS.get(n, '#334155')};"
        f"color:{NODE_COLORS.get(n, '#334155')};font-family:monospace;font-weight:700'>{n}</span>"
        for n in visited_nodes
    ]
    return "<div style='line-height:2.2'>" + " → ".join(badges) + "</div>"


def get_offline_mermaid() -> str:
    """LLM·임베딩 생성 없이 6노드 CRAG 그래프 배선만 컴파일해 Mermaid 코드를 추출합니다($0)."""
    dummy = CRAGChains(None, None, None, None, None)
    return build_crag_graph(None, chains=dummy, variant="u05_12").get_graph().draw_mermaid()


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
    st.set_page_config(page_title="Unit 05-13 Step 1 · 그래프 & 경로 배지 UI", page_icon="🧭", layout="wide")
    st.title("🧭 Step 1 · CRAG 그래프 구조도 & 경로 배지 뷰어 ($0 UI 골격)")

    with st.sidebar:
        st.subheader("📐 6노드 CRAG Mermaid 구조도")
        render_mermaid_diagram(get_offline_mermaid())

    choice = st.radio("대표 경로 샘플 선택", list(SAMPLE_ROUTES), horizontal=True, key="sample_route")
    res = SAMPLE_ROUTES[choice]

    left, right = st.columns([1.15, 1.0], gap="large")
    with left:
        st.markdown(f"**질문** · {res['question']}")
        (st.success if res["outcome"] == "generated" else st.warning)(res["answer"])
        m1, m2, m3 = st.columns(3)
        m1.metric("대상 등급", res["target_model"])
        m2.metric("적용 판본", res["target_version"])
        m3.metric("재검색 횟수", f"{res['retry_count']}회")
        if res["retry_count"]:
            st.info(f"재작성 검색어: `{res['search_query']}`")
    with right:
        st.markdown("#### 🧭 실제 거친 노드 경로")
        st.markdown(render_path_badges(res["visited_nodes"]), unsafe_allow_html=True)
        with st.expander("📋 라운드별 채택/탈락 사유 (grade_logs)", expanded=True):
            for log in res["grade_logs"]:
                mark = "✅ PASS" if log["passed"] else "❌ FAIL"
                st.markdown(f"- **R{log['attempt']} {mark}** {log['product_model']} {log['version']} {log['page_num']}쪽 — {log['reason']}")


if __name__ == "__main__":
    main()
