"""부록 A-02 · A-08 실행형 스튜디오: MarkItDown 다형식 오피스 RAG · 실시간 st.write_stream · 음성 AI 스튜디오."""

from __future__ import annotations

import io
import os
import re
import tempfile
from pathlib import Path
from typing import Iterator

import openpyxl
import streamlit as st
from langchain_text_splitters import MarkdownHeaderTextSplitter
from markitdown import MarkItDown
from pptx import Presentation

from appendix_lab import load_appendix_env

load_appendix_env()

VOICE_COMPLIANCE_RX = re.compile(r"(원금\s*100%\s*보장|무조건\s*수익|손실\s*가능성\s*0%)")
VOICE_POLICY_GUIDE = (
    "프레시마켓 공식 전화 상담 AI로서 기호 없는 구어체 2문장 이내로 안내하세요. "
    "신선·냉동식품 해동 사고는 수령 후 24시간 이내 사진 접수 시 100% 환불되며, 50,000원 초과 보상은 매니저 승인 대기열로 이관됩니다."
)


def scrub_voice_script(text: str) -> str:
    return VOICE_COMPLIANCE_RX.sub("원금 손실 가능성 고지 대상", text)


def build_sample_xlsx_bytes() -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "정산수수료표"
    ws.append(["등급코드", "대상파트너", "정산주기", "수수료율", "보냉백분실차감"])
    ws.append(["FP-100", "새벽배송 직매입", "D+1 영업일", "4.5%", "9,000원"])
    ws.append(["TB-200", "일반택배 위탁", "D+3 영업일", "6.8%", "해당없음"])
    ws.append(["VIP-300", "친환경 산지직송", "당일 정산", "3.2%", "5,000원"])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def build_sample_pptx_bytes() -> bytes:
    prs = Presentation()
    layout = prs.slide_layouts[1]
    s1 = prs.slides.add_slide(layout)
    s1.shapes.title.text = "2027 프레시마켓 환불·보상 운영 기준"
    s1.placeholders[1].text = "신선식품 해동 사고는 수령 후 24시간 이내 사진 접수 시 100% 즉시 환불합니다."
    s2 = prs.slides.add_slide(layout)
    s2.shapes.title.text = "고객센터 야간 에이전트 이관 규칙"
    s2.placeholders[1].text = "50,000원 초과 보상은 자동 결제하지 않고 반드시 HITL 승인 대기열로 전환합니다."
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


def convert_office_bytes_to_markdown(raw_bytes: bytes, suffix: str) -> str:
    converter = MarkItDown()
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(raw_bytes)
        tmp_path = Path(tmp.name)
    try:
        res = converter.convert(str(tmp_path))
        return res.text_content.strip()
    finally:
        tmp_path.unlink(missing_ok=True)


def deterministic_token_stream(question: str, md_context: str) -> Iterator[str]:
    answer = (
        f"질문(`{question}`)에 대해 변환된 오피스 문서({len(md_context)}자)를 확인했습니다. "
        "새벽배송 직매입(FP-100) 정산 주기는 **D+1 영업일(수수료 4.5%)**이며, "
        "50,000원 초과 보상은 **HITL 사람 승인 대기열**로 자동 전환됩니다."
    )
    for word in answer.split(" "):
        yield word + " "


def live_openai_token_stream(question: str, md_context: str) -> Iterator[str]:
    from openai import OpenAI

    client = OpenAI()
    stream = client.responses.create(
        model="gpt-6-luna",
        reasoning={"effort": "none"},
        instructions="제공된 마크다운 오피스 문서 근거만 사용해 한국어로 간결하고 정확하게 답하세요.",
        input=f"[오피스 문서]\n{md_context}\n\n[질문]\n{question}",
        stream=True,
    )
    for event in stream:
        if getattr(event, "type", "") == "response.output_text.delta":
            yield event.delta


st.set_page_config(page_title="V15 다형식 오피스 & 음성 AI 스튜디오", page_icon="📑", layout="wide")
st.title("📑 다형식 오피스(MarkItDown) · 실시간 스트리밍(`st.write_stream`) · 음성 AI 스튜디오")
st.caption("선택 심화 부록 A-02 · A-08 | 엑셀·파워포인트 표 구조 보존 변환과 실시간 토큰 스트리밍·음성 파이프라인")

mode = st.sidebar.radio(
    "실행 모드",
    options=["프리셋 리플레이 ($0 · 즉시 검증)", "실제 OpenAI API 호출 (.env)"],
    index=0,
    key="studio_mode",
)

tab_office, tab_voice = st.tabs(["📊 오피스 문서(XLSX · PPTX) RAG & st.write_stream", "🎙️ 음성 상담 파이프라인 (STT → Agent → TTS)"])

with tab_office:
    doc_kind = st.selectbox("변환할 샘플 오피스 문서 선택", ["정산수수료표.xlsx", "운영브리핑.pptx"], key="doc_kind")
    raw = build_sample_xlsx_bytes() if doc_kind.endswith(".xlsx") else build_sample_pptx_bytes()
    suffix = ".xlsx" if doc_kind.endswith(".xlsx") else ".pptx"
    md_text = convert_office_bytes_to_markdown(raw, suffix)

    splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")])
    chunks = splitter.split_text(md_text)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("1) MarkItDown 변환 마크다운")
        st.code(md_text[:1200], language="markdown")
    with col2:
        st.subheader(f"2) 계층 분할 결과 ({len(chunks)}개 섹션 청크)")
        for idx, ch in enumerate(chunks, 1):
            st.markdown(f"**청크 {idx}** · 메타데이터: `{ch.metadata}`")
            st.caption(ch.page_content[:220])

    query = st.text_input("오피스 문서 기반 질문", value="FP-100 등급 정산 주기와 5만 원 초과 보상 규칙은?", key="office_q")
    clicked = st.button("실시간 스트리밍 답변 실행 (st.write_stream)", key="run_stream_btn")
    if clicked:
        with st.chat_message("assistant"):
            use_live = mode.startswith("실제") and bool(os.environ.get("OPENAI_API_KEY"))
            gen = live_openai_token_stream(query, md_text) if use_live else deterministic_token_stream(query, md_text)
            final_text = st.write_stream(gen)
        st.session_state["last_streamed_answer"] = str(final_text)
    elif "last_streamed_answer" in st.session_state:
        # 위젯을 조작해 Rerun이 발생해도 직전 스트리밍 완료 답변을 화면에 보존(A-02 주의사항 실전 적용)
        with st.chat_message("assistant"):
            st.markdown(st.session_state["last_streamed_answer"])

with tab_voice:
    st.markdown(
        "**파일 기반 음성 왕복 + 정책 가드레일 재사용**: `고객 음성(TTS/업로드) → OpenAI STT → 약관 지침 에이전트 + 금소법 출력 정화기 → OpenAI TTS`"
    )
    customer_utterance = st.text_input(
        "테스트할 고객 음성 발화 문장",
        value="새벽에 받은 냉동 만두가 다 녹아 있었어요. 환불 절차가 어떻게 되나요?",
        key="voice_input_text",
    )
    if st.button("음성 파이프라인 시뮬레이션 / 실행", key="run_voice_btn"):
        if mode.startswith("실제") and os.environ.get("OPENAI_API_KEY"):
            from openai import OpenAI

            client = OpenAI()
            tts_in = client.audio.speech.create(model="gpt-4o-mini-tts", voice="alloy", input=customer_utterance, response_format="wav")
            wav_bytes = tts_in.read()
            transcript = client.audio.transcriptions.create(
                model="gpt-4o-mini-transcribe",
                file=("customer.wav", io.BytesIO(wav_bytes), "audio/wav"),
            )
            agent_resp = client.responses.create(model="gpt-6-luna", reasoning={"effort": "none"}, instructions=VOICE_POLICY_GUIDE, input=transcript.text)
            safe_script = scrub_voice_script(agent_resp.output_text)
            tts_out = client.audio.speech.create(model="gpt-4o-mini-tts", voice="nova", input=safe_script, response_format="mp3")
            st.success(f"STT 전사 결과: {transcript.text}")
            st.info(f"가드레일 검증 후 음성 응답 원고: {safe_script}")
            st.audio(tts_out.read(), format="audio/mp3")
        else:
            safe_preset = scrub_voice_script("수령 후 24시간 이내 해동 사진을 접수해 주시면 100% 즉시 환불을 도와드립니다.")
            st.success(f"[프리셋 STT 전사] {customer_utterance}")
            st.info(f"[프리셋 가드레일 검증 응답] {safe_preset}")
