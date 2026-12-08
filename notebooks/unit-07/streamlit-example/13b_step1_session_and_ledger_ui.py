"""Unit 07-13b Step 1 · $0 Rerun & 세션 원장(notices · orders) UI

실행 (저장소 루트에서):
    uv run streamlit run notebooks/unit-07/streamlit-example/13b_step1_session_and_ledger_ui.py

LLM 호출이나 DB 컨테이너 없이($0), 일반 지역 변수(local_clicks = 0)와
st.session_state(thread_id · rerun_count · notices · orders)의 Rerun 차이를 클릭으로 확인합니다.
"""

import uuid

import streamlit as st

st.set_page_config(page_title="13b Step 1 · Rerun & 세션 원장 UI ($0)", page_icon="🔄", layout="wide")

# ── 1) 최초 1회 초기화 가드: Rerun이 반복되어도 사라지면 안 되는 값은 session_state에 보관 ──
if "thread_id" not in st.session_state:
    st.session_state.thread_id = f"club-{uuid.uuid4().hex[:8]}"
    st.session_state.rerun_count = 0
    st.session_state.session_clicks = 0
    st.session_state.notices = []
    st.session_state.orders = []
    st.session_state.club = {"notices": st.session_state.notices, "orders": st.session_state.orders}

st.session_state.rerun_count += 1  # 버튼을 누를 때마다 스크립트가 1행부터 다시 실행됨

# ── 2) 사이드바: thread_id · Rerun 횟수 · 실시간 동아리 원장 · 새 세션 초기화 ──
with st.sidebar:
    st.title("🧾 동아리 세션 원장 ($0)")
    st.caption(f"thread_id: `{st.session_state.thread_id}`")
    spent = sum(o["amount_krw"] for o in st.session_state.orders)
    st.metric("스크립트 Rerun 횟수", f"{st.session_state.rerun_count}회")
    st.metric("남은 동아리 예산", f"{200000 - spent:,}원")
    if st.button("🔄 새 세션 초기화", key="btn_reset"):
        st.session_state.clear()  # 새 thread_id와 빈 원장으로 처음부터 다시 시작
        st.rerun()
    st.subheader("📋 게시된 공지 (notices)")
    st.write(st.session_state.notices or "없음")
    st.subheader("🧾 확정된 발주 (orders)")
    st.write(st.session_state.orders or "없음")

# ── 3) 본문: 일반 지역 변수 vs st.session_state 누적 및 원장 기록 비교 ──
st.title("🔄 Step 1 · Rerun 멘탈 모델과 세션 원장 UI ($0)")
st.caption("버튼을 클릭할 때마다 파일 전체가 1행부터 다시 실행됩니다. 왼쪽과 오른쪽 숫자를 비교해 보세요.")

col_local, col_state = st.columns(2)

with col_local:
    st.subheader("❌ 일반 지역 변수 (`local_clicks = 0`)")
    local_clicks = 0  # 매 Rerun마다 0으로 다시 시작!
    if st.button("일반 변수 클릭 (+1)", key="btn_local"):
        local_clicks += 1
    st.metric("일반 변수 클릭 수", local_clicks)
    st.error("매 실행마다 `local_clicks = 0`이 다시 실행되어 몇 번을 눌러도 1을 넘지 못합니다.")

with col_state:
    st.subheader("✅ `st.session_state` 보관함")
    if st.button("session_state 클릭 (+1)", key="btn_state", type="primary"):
        st.session_state.session_clicks += 1
    st.metric("session_state 클릭 수", st.session_state.session_clicks)
    c1, c2 = st.columns(2)
    if c1.button("📋 샘플 공지 추가 ($0)", key="btn_add_notice"):
        n = len(st.session_state.notices) + 1
        st.session_state.notices.append({"title": f"MT 안내 #{n}", "body": "토요일 10시 정문 집합"})
        st.rerun()
    if c2.button("🧾 샘플 발주 추가 ($0)", key="btn_add_order"):
        st.session_state.orders.append({"item": "모임 간식", "amount_krw": 30000})
        st.rerun()
    st.success("`thread_id`와 공지·발주 원장이 Rerun 사이에도 그대로 유지됩니다!")
