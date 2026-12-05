"""전반부 RAG·LangGraph·LangSmith 공통 실습용 프레시마켓(FreshMarket) 한국어 PDF 문서 4종 및 골든 데이터셋 생성 스크립트."""

from __future__ import annotations

from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import unicodedata

from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "data" / "docs"
EVAL_DIR = ROOT / "data" / "eval"
DOCS_DIR.mkdir(parents=True, exist_ok=True)
EVAL_DIR.mkdir(parents=True, exist_ok=True)

# 내장 한국어 CID 폰트 등록 (별도 외부 폰트 파일 없이 모든 OS에서 동작)
pdfmetrics.registerFont(UnicodeCIDFont("HYSMyeongJo-Medium"))
FONT_NAME = "HYSMyeongJo-Medium"

TITLE_STYLE = ParagraphStyle("TitleKo", fontName=FONT_NAME, fontSize=15.5, leading=23, spaceAfter=10)
H2_STYLE = ParagraphStyle("H2Ko", fontName=FONT_NAME, fontSize=12.2, leading=18.5, spaceBefore=10, spaceAfter=6)
BODY_STYLE = ParagraphStyle("BodyKo", fontName=FONT_NAME, fontSize=10.0, leading=16.2, spaceAfter=8)
SMALL_NOTE_STYLE = ParagraphStyle(
    "SmallNoteKo", fontName=FONT_NAME, fontSize=9.0, leading=14.0, textColor=colors.HexColor("#334155"), spaceBefore=6
)
HEADER_NOTE = ParagraphStyle(
    "HeaderKo", fontName=FONT_NAME, fontSize=8.5, leading=12, textColor=colors.grey, spaceAfter=10
)


def make_header_callback(header_text: str):
    def _draw_header(canvas, doc):
        canvas.saveState()
        canvas.setFont(FONT_NAME, 8.5)
        canvas.setFillColor(colors.grey)
        # 매 쪽 반복 머리글 (청킹 시 반복 머리글 관찰 및 정제 실습용)
        canvas.drawString(48, A4[1] - 32, header_text)
        canvas.drawRightString(A4[0] - 48, 28, f"- {doc.page}쪽 -")
        canvas.restoreState()

    return _draw_header


def _load_korean_pil_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        ("/System/Library/Fonts/AppleSDGothicNeo.ttc", 6 if bold else 0),
        ("/System/Library/Fonts/Supplemental/AppleGothic.ttf", 0),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
        ("/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf" if bold else "/usr/share/fonts/truetype/nanum/NanumGothic.ttf", 0),
    ]
    for font_path, idx in candidates:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, size=size, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(font_path, size=size)
                except Exception:
                    continue
    return ImageFont.load_default()


def build_cs_claim_chart_png() -> bytes:
    """차트 수치가 PDF 텍스트 레이어에 남지 않도록 1584x605 RGB PNG 막대 차트 이미지를 생성합니다."""
    width, height = 1584, 605
    img = PILImage.new("RGB", (width, height), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    # 외곽 카드 테두리
    draw.rounded_rectangle((16, 16, width - 16, height - 16), radius=24, fill="#FFFFFF", outline="#CBD5E1", width=3)

    title_font = _load_korean_pil_font(34, bold=True)
    sub_font = _load_korean_pil_font(22, bold=False)
    label_font = _load_korean_pil_font(26, bold=True)
    val_font = _load_korean_pil_font(26, bold=True)
    axis_font = _load_korean_pil_font(20, bold=False)

    draw.text(
        (56, 44),
        "2026년 하반기 프레시마켓 CS 클레임 사유별 비중",
        fill="#0F172A",
        font=title_font,
    )
    draw.text(
        (56, 92),
        "조사 기준: 2026년 하반기 공식 고객행복센터 유상 회수·클레임 접수 통계 (월평균 총 500건)",
        fill="#475569",
        font=sub_font,
    )

    items = [
        ("상온 방치 해동", 64, 320, "#2563EB", "#DBEAFE"),
        ("포장 박스 눌림", 21, 105, "#0D9488", "#CCFBF1"),
        ("공동현관 출입 지연", 10, 50, "#D97706", "#FEF3C7"),
        ("배송지 오기재", 5, 25, "#E11D48", "#FFE4E6"),
    ]

    chart_left = 360
    chart_right = 1230
    max_bar_w = chart_right - chart_left
    top_y = 165
    row_gap = 92
    bar_h = 52

    # 수직 보조선 (0%, 20%, 40%, 60%, 80%)
    for pct_tick in (0, 20, 40, 60, 80):
        tx = chart_left + int(max_bar_w * (pct_tick / 80.0))
        draw.line([(tx, top_y - 14), (tx, top_y + row_gap * 3 + bar_h + 14)], fill="#E2E8F0", width=2)
        draw.text((tx - 18, top_y + row_gap * 3 + bar_h + 22), f"{pct_tick}%", fill="#64748B", font=axis_font)

    for idx, (name, pct, cases, bar_color, badge_bg) in enumerate(items):
        y0 = top_y + idx * row_gap
        y1 = y0 + bar_h
        # 항목 라벨
        draw.text((58, y0 + 10), name, fill="#1E293B", font=label_font)
        # 트랙 배경
        draw.rounded_rectangle((chart_left, y0, chart_right, y1), radius=12, fill="#F1F5F9")
        # 실제 막대 (80% 만점 스케일)
        bw = max(int(max_bar_w * (pct / 80.0)), 28)
        draw.rounded_rectangle((chart_left, y0, chart_left + bw, y1), radius=12, fill=bar_color)
        # 우측 수치 배지 (비중 % + 월 건수)
        val_x = chart_left + bw + 22
        draw.rounded_rectangle((val_x - 10, y0 + 4, val_x + 250, y1 - 4), radius=10, fill=badge_bg)
        draw.text((val_x + 4, y0 + 9), f"{pct}% (월 {cases}건)", fill="#0F172A", font=val_font)

    buf = BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def build_p100_v1() -> None:
    path = DOCS_DIR / "freshmarket_p100_guide_v1.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4, topMargin=54, bottomMargin=48, leftMargin=48, rightMargin=48)
    header_cb = make_header_callback("[반복 머리글] 프레시마켓 프레시패스 P100 이용가이드 (구약관 v1.0 · 2025.03)")
    story = [
        Paragraph("프레시마켓 프레시패스 P100 (FreshPass P100) 이용가이드 — 구약관 v1.0", TITLE_STYLE),
        Paragraph("문서번호: FM-P100-2025-V1 | 발행일: 2025년 3월 10일 | 적용 대상: P100 프레시패스 새벽배송 멤버십", HEADER_NOTE),
        Paragraph("1. 서비스 개요 및 주요 혜택", H2_STYLE),
        Paragraph(
            "프레시마켓 프레시패스 P100(이하 P형 새벽배송 멤버십)은 밤 11시 마감 주문 시 익일 오전 7시 전 문 앞까지 "
            "신선식품과 생활용품을 배송하는 멤버십입니다. 구약관(v1.0) 기준 모든 냉장·냉동 상품은 일회용 종이 보냉박스로만 배송됩니다.",
            BODY_STYLE,
        ),
        Table(
            [
                ["항목", "P100 (구약관 v1.0 기준)", "비고"],
                ["배송 구분", "P형 새벽배송 멤버십 (프레시패스 P100, 밤 11시 마감 → 익일 오전 7시 전 문 앞 도착)", "수도권·충청권"],
                ["다회용 알루미늄 보냉백", "미지원 (일회용 종이 보냉박스 배송만 제공)", "v1.0 제한사항"],
                ["무료 새벽배송 기준", "건당 20,000원 이상 주문 시 무료 배송", "미만 시 3,000원"],
                ["신선도 보장 기간", "수령 후 48시간 이내 접수 (결제일로부터 멤버십 약관 유효 1년)", "사진 증빙 필수"],
                ["단순 변심 반품 기한", "상품 수령일로부터 7일 이내", "밀봉 개봉 시 불가"],
            ],
            colWidths=[118, 248, 114],
            style=TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                    ("FONTSIZE", (0, 0), (-1, -1), 9.2),
                    ("LEADING", (0, 0), (-1, -1), 13.5),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("PADDING", (0, 0), (-1, -1), 6),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            ),
        ),
        Spacer(1, 12),
        Paragraph("2. 교환·반품 정책 (2025년 구약관 v1.0 기준)", H2_STYLE),
        Paragraph(
            "주문 후 단순 변심에 의한 환불 및 반품은 상품 수령일로부터 7일 이내에 고객센터에 접수해야 합니다. "
            "밀봉 포장을 개봉한 경우에는 초기 불량 확인서가 있을 때에만 교환이 가능합니다.",
            BODY_STYLE,
        ),
        PageBreak(),
        Paragraph("3. 포장 및 냉장·냉동 배송 안내", H2_STYLE),
        Paragraph(
            "P100 v1.0 새벽배송은 전량 일회용 친환경 종이 보냉박스와 물 아이스팩·드라이아이스로 포장되어 출고되며, "
            "다회용 알루미늄 보냉백 대여 및 자동 회수 기능은 지원하지 않습니다. 수령 직후 냉장(0~10℃) 및 냉동(-18℃ 이하) 보관을 권장합니다.",
            BODY_STYLE,
        ),
        Spacer(1, 235),
        Paragraph("4. 100% 신선도 보장 무상 반품·교환 원칙 (쪽 경계 주의 조항)", H2_STYLE),
        Paragraph(
            "프레시패스 P100 회원의 주문 상품은 수령일로부터 신선도 보장 기준(및 일반 생활용품 무상 품질보증 1년) 이내에 "
            "배송 중 파손·변질 등 정상적인 보관 상태에서 발생한 품질 이상이 확인될 경우 100% 무상으로 교환 또는 전액 환불합니다.",
            BODY_STYLE,
        ),
        PageBreak(),
        Paragraph(
            "단, 직전 조항의 무상 교환·환불 원칙에도 불구하고 ① 수령 완료 알림 이후 고객 부주의로 냉장·냉동 식품을 6시간 이상 상온에 방치하여 해동·변질된 경우, "
            "② 밀봉 씰을 개봉했거나 구성품·사은품을 일부 소비·분리한 경우, ③ 지정 회수 장소 외 임의 폐기로 실물 회수가 불가능한 경우에는 "
            "무상 반품 대상에서 제외되어 유상 회수비 또는 반품 불가가 적용됩니다.",
            BODY_STYLE,
        ),
        Paragraph("5. 고객행복센터 연락처", H2_STYLE),
        Paragraph("전담 대표번호: 1588-0100 (평일 09:00~18:00, 주말·공휴일 휴무)", BODY_STYLE),
    ]
    doc.build(story, onFirstPage=header_cb, onLaterPages=header_cb)


def build_p100_v2() -> None:
    path = DOCS_DIR / "freshmarket_p100_guide_v2.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4, topMargin=54, bottomMargin=48, leftMargin=48, rightMargin=48)
    header_cb = make_header_callback("[반복 머리글] 프레시마켓 프레시패스 P100 이용가이드 (개정약관 v2.0 · 2026.09)")
    story = [
        Paragraph("프레시마켓 프레시패스 P100 (FreshPass P100) 이용가이드 — 개정약관 v2.0", TITLE_STYLE),
        Paragraph(
            "문서번호: FM-P100-2026-V2 | 개정일: 2026년 9월 1일 | 적용 대상: P100 프레시패스 새벽배송 멤버십 (최신 현행 기준)",
            HEADER_NOTE,
        ),
        Paragraph("1. 서비스 개요 및 개정 주요 혜택", H2_STYLE),
        Paragraph(
            "프레시마켓 프레시패스 P100(이하 P형 새벽배송 멤버십)은 밤 11시 마감 주문 시 익일 오전 7시 전 문 앞 도착을 보장하는 프리미엄 새벽배송 서비스입니다. "
            "2026년 9월 개정약관(v2.0)부터는 에코백 v2.4 규격의 다회용 알루미늄 보냉백 자동 회수 서비스가 새롭게 지원되며 무료 새벽배송 기준도 완화되었습니다.",
            BODY_STYLE,
        ),
        Table(
            [
                ["항목", "P100 (개정약관 v2.0 현행 기준)", "구약관 대비 변경점"],
                ["배송 구분", "P형 새벽배송 멤버십 (프레시패스 P100, 밤 11시 마감 → 익일 오전 7시 전 문 앞 도착)", "동일"],
                ["다회용 알루미늄 보냉백", "지원 (다음 주문 시 문 앞에 두면 자동 무료 회수)", "v2.0 신규 도입"],
                ["무료 새벽배송 기준", "건당 15,000원 이상 주문 시 무료 배송", "기존 20,000원에서 15,000원으로 완화"],
                ["신선도 보장 접수", "수령 후 48시간 이내 앱 사진 접수 (에코백 v2.4 보냉 기준)", "동일"],
                ["단순 변심 반품 기한", "상품 수령일로부터 14일 이내", "기존 7일에서 14일로 연장"],
            ],
            colWidths=[118, 240, 122],
            style=TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                    ("FONTSIZE", (0, 0), (-1, -1), 9.2),
                    ("LEADING", (0, 0), (-1, -1), 13.5),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DBEAFE")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("PADDING", (0, 0), (-1, -1), 6),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            ),
        ),
        Spacer(1, 12),
        Paragraph("2. 교환·반품 정책 (2026년 개정약관 v2.0 현행 기준)", H2_STYLE),
        Paragraph(
            "소비자 권익 강화를 위해 2026년 9월 1일 이후 주문분부터 단순 변심 반품 기한이 상품 수령일로부터 14일 이내로 연장되었습니다. "
            "단, 외관 훼손이나 본품 개봉이 없는 미사용 일반 상품 기준이며, 외포장 택배 박스 개봉만 한 미사용 상태는 14일 이내 반품 접수가 가능합니다.",
            BODY_STYLE,
        ),
        PageBreak(),
        Paragraph("3. 다회용 알루미늄 보냉백 자동 회수 조건 (에코백 v2.4 규격)", H2_STYLE),
        Paragraph(
            "다음 주문 결제 시 [보냉백 회수 신청]을 체크하고 잔여 보증금 0원 조건이 충족되면 배송 기사가 문 앞 보냉백을 자동 무료 회수합니다. "
            "단, 미주문 상태로 30일 경과 시 고객행복센터 방문 회수 접수가 필요하며, 도서·산간 일부 지역은 일회용 종이 보냉박스로 자동 전환됩니다.",
            BODY_STYLE,
        ),
        Spacer(1, 230),
        Paragraph("4. 신선도 보장 및 무상 반품·교환 원칙 (본문 — 다음 쪽 예외 필독)", H2_STYLE),
        Paragraph(
            "프레시패스 P100 일반 생활용품의 무상 품질보증 기간은 결제일로부터 1년(신선식품 48시간)이며, 정상 보관 중 파손·변질 시 100% 무상 교환·환불됩니다.",
            BODY_STYLE,
        ),
        PageBreak(),
        Paragraph(
            "단, 앞 쪽의 무상 교환·환불 원칙에도 불구하고 ① 수령 알림 후 6시간 이상 상온 방치로 해동된 경우, ② 밀봉 씰 개봉 또는 사은품·구성품 일부 소비·임의 소분 흔적이 있는 경우, "
            "③ 냉동 전용 드라이아이스 보냉팩을 임의 제거 후 재냉동한 경우에는 유상 회수비가 부과되며 무상 반품 대상에서 제외됩니다.",
            BODY_STYLE,
        ),
        Paragraph("5. 이용 제한 안내", H2_STYLE),
        Paragraph(
            "본 멤버십은 해외 직배송 대행이나 무인택배함 냉동 보관 기능은 지원하지 않으므로 새벽 시간대 공동현관 출입 방법을 미리 등록해 주십시오.",
            BODY_STYLE,
        ),
    ]
    doc.build(story, onFirstPage=header_cb, onLaterPages=header_cb)


def build_b200_v2() -> None:
    path = DOCS_DIR / "freshmarket_b200_guide_v2.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4, topMargin=54, bottomMargin=48, leftMargin=48, rightMargin=48)
    header_cb = make_header_callback("[반복 머리글] 프레시마켓 일반택배 베이직 B200 이용가이드 (일반택배 v2.0 · 2026.09)")
    story = [
        Paragraph("프레시마켓 일반택배 베이직 B200 (Basic B200) 이용가이드 — v2.0", TITLE_STYLE),
        Paragraph("문서번호: FM-B200-2026-V2 | 발행일: 2026년 9월 1일 | 적용 대상: B200 일반택배 베이직 등급", HEADER_NOTE),
        Paragraph("1. 등급 개요 및 P형(프레시패스 P100)과의 차이점", H2_STYLE),
        Paragraph(
            "프레시마켓 일반택배 베이직 B200(이하 B형 주간 일반택배 등급)은 유료 멤버십 가입 없이 출고 후 1~2일 내 주간 택배로 상품을 수령하는 기본 등급입니다. "
            "새벽배송 멤버십인 P100과 달리 새벽배송 및 다회용 알루미늄 보냉백을 지원하지 않으며 일반 스티로폼·종이 택배 상자로만 발송됩니다.",
            BODY_STYLE,
        ),
        Table(
            [
                ["항목", "B200 (일반택배 B형 기준)", "주의사항"],
                ["배송 구분", "B형 주간 일반택배 (베이직 B200, 출고 후 1~2일 내 택배 도착, 새벽배송 미지원)", "주간 일반택배 전용"],
                ["다회용 알루미늄 보냉백", "미지원 (일반 스티로폼·종이 택배 상자 전용, 문 앞 자동 회수 불가)", "P100과 혼동 주의"],
                ["무료 배송 기준", "건당 30,000원 이상 주문 시 무료 배송", "P100(15,000원)과 다름"],
                ["일반 생활용품 품질보증", "결제일로부터 6개월 (소모성 주방용품은 3개월)", "P100(1년)과 다름"],
                ["단순 변심 반품 기한", "수령일로부터 14일 이내 가능하나 왕복 반품 택배비 6,000원 부과", "미개봉 상품 기준"],
            ],
            colWidths=[118, 244, 118],
            style=TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                    ("FONTSIZE", (0, 0), (-1, -1), 9.2),
                    ("LEADING", (0, 0), (-1, -1), 13.5),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FEF3C7")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("PADDING", (0, 0), (-1, -1), 6),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            ),
        ),
        Spacer(1, 12),
        Paragraph("2. 자주 묻는 질문 및 오인용 주의 안내", H2_STYLE),
        Paragraph(
            "베이직 B200은 전국 위탁 택배망으로 운영되므로 문 앞 다회용 알루미늄 보냉백 대여나 자동 회수 기능을 지원하지 않습니다. "
            "익일 오전 7시 전 새벽배송, 건당 15,000원 이상 무료 배송, 다회용 알루미늄 보냉백 자동 회수가 필요한 고객은 프레시패스 P100(개정약관 v2.0)을 선택해야 합니다.",
            BODY_STYLE,
        ),
        Paragraph("3. B200 교환·반품 기준", H2_STYLE),
        Paragraph(
            "B200 역시 2026년 9월 기준 수령일로부터 14일 이내 미개봉 상품의 단순 변심 반품이 가능하나 왕복 반품 택배비 6,000원이 부과되며, "
            "일반 생활용품 무상 품질보증 기간은 6개월(소모성 주방용품 3개월)로 적용됩니다.",
            BODY_STYLE,
        ),
    ]
    doc.build(story, onFirstPage=header_cb, onLaterPages=header_cb)


def build_p100_fee_and_chart_v2() -> None:
    path = DOCS_DIR / "freshmarket_p100_fee_and_chart_v2.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4, topMargin=48, bottomMargin=42, leftMargin=48, rightMargin=48)
    header_cb = make_header_callback("[반복 머리글] 프레시마켓 회수·재포장 수수료 단가표 및 CS 접수 통계 (개정약관 v2.0 · 2026.09)")

    chart_png_bytes = build_cs_claim_chart_png()
    chart_flowable = RLImage(BytesIO(chart_png_bytes), width=480, height=183)

    fee_table_data = [
        ["구분", "품목 유형 및 처리 항목", "일반 방문 회수 비용 (단위: 원)", "", "", "프레시패스 P100\n특례가"],
        ["", "", "기본 수거비", "냉장·냉동 재포장비", "일반 합계", ""],
        ["상온·생활", "일반 상온 생활용품 방문 회수", "3,000", "0", "3,000", "월 1회 무료"],
        ["콜드체인", "냉장·냉동 밀키트 해동 회수·폐기", "4,000", "5,000", "9,000", "6,000"],
        ["", "신선 정육·수산 보냉팩 훼손 재포장", "4,000", "4,000", "8,000", "5,000"],
        ["특수·용기", "대용량 선물세트·보냉백 분실 변상", "5,000", "10,000", "15,000", "12,000"],
    ]

    story = [
        Paragraph("프레시마켓 회수·재포장 수수료 단가표 및 CS 접수 통계 — v2.0", TITLE_STYLE),
        Paragraph(
            "문서번호: FM-P100-FEE-2026-V2 | 제4조의2 회수·재포장 실비 부과 기준 | 시행일: 2026년 9월 1일",
            HEADER_NOTE,
        ),
        Paragraph("1. 유상 회수 및 냉장·냉동 재포장 표준 수수료 단가표 (병합 헤더 기준)", H2_STYLE),
        Paragraph(
            "수령 알림 후 6시간 초과 방치 변질, 밀봉 씰 개봉, 보냉백 장기 미반납 등 무상 반품 제외 판정 건은 제4조의2에 따라 "
            "아래 단가표의 실비가 부과됩니다. 프레시패스 P100 회원은 일반 합계 대비 감면된 멤버십 특례가가 적용됩니다.",
            BODY_STYLE,
        ),
        Table(
            fee_table_data,
            colWidths=[62, 152, 64, 78, 58, 66],
            style=TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.6),
                    ("LEADING", (0, 0), (-1, -1), 12.0),
                    ("SPAN", (0, 0), (0, 1)),
                    ("SPAN", (1, 0), (1, 1)),
                    ("SPAN", (2, 0), (4, 0)),
                    ("SPAN", (5, 0), (5, 1)),
                    ("SPAN", (0, 3), (0, 4)),
                    ("BACKGROUND", (0, 0), (-1, 1), colors.HexColor("#DBEAFE")),
                    ("BACKGROUND", (0, 2), (0, -1), colors.HexColor("#F8FAFC")),
                    ("ALIGN", (0, 0), (-1, 1), "CENTER"),
                    ("ALIGN", (2, 2), (-1, -1), "RIGHT"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#64748B")),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            ),
        ),
        Spacer(1, 10),
        Paragraph("2. 월별 CS 클레임 사유별 접수 비중 및 건수 차트 (2026년 하반기 실측)", H2_STYLE),
        Paragraph(
            "아래 막대 차트는 고객행복센터에 접수된 유상 회수·클레임 건(월평균 500건)의 세부 사유별 비중과 월평균 건수를 "
            "집계한 시각 자료입니다. 사유별 정확한 백분율과 건수 수치는 차트 이미지 내 표기를 기준으로 인용하십시오.",
            BODY_STYLE,
        ),
        chart_flowable,
        Paragraph(
            "※ 유의사항: 밀봉 씰 파손 후 변질이 심해 위생상 재입고가 불가한 식품은 전량 폐기 처리되며 보냉백 분실 시 변상금이 청구됩니다.",
            SMALL_NOTE_STYLE,
        ),
    ]
    doc.build(story, onFirstPage=header_cb, onLaterPages=header_cb)


def copy_spri_pdf() -> None:
    ref_root = ROOT / "reference"
    if not ref_root.exists():
        return
    for p in ref_root.rglob("*.pdf"):
        if "SPRI" in unicodedata.normalize("NFC", p.name):
            shutil.copy2(p, DOCS_DIR / "spri_ai_brief_2023_12.pdf")
            break


EXPECTED_DOC_NAMES = frozenset(
    {
        "spri_ai_brief_2023_12.pdf",
        "freshmarket_p100_guide_v1.pdf",
        "freshmarket_p100_guide_v2.pdf",
        "freshmarket_b200_guide_v2.pdf",
        "freshmarket_p100_fee_and_chart_v2.pdf",
    }
)


def clean_legacy_pdfs() -> None:
    for pdf_path in DOCS_DIR.glob("*.pdf"):
        if pdf_path.name not in EXPECTED_DOC_NAMES:
            pdf_path.unlink()


def build_golden_dataset() -> list[dict]:
    items = [
        {
            "id": "Q01",
            "split": "dev",
            "question": "2026년 10월에 주문한 프레시패스 P100 일반 상품의 단순 변심 반품 신청 기한은 며칠 이내인가요?",
            "target_model": "P100",
            "target_version": "v2.0",
            "expected_source": "freshmarket_p100_guide_v2.pdf",
            "expected_pages": [1],
            "must_include": ["14일"],
            "must_not_include": ["7일 이내에 고객센터에 접수해야 합니다"],
            "should_abstain": False,
            "note": "구약관(7일)과 개정약관(14일) 중 현행 개정약관 v2.0을 적용해야 하는 대표 문항",
        },
        {
            "id": "Q02",
            "split": "dev",
            "question": "2025년 4월 구약관(v1.0) 기준으로 안내되던 P100의 단순 변심 반품 기한과 밀봉 포장 개봉 시 조건은 무엇이었나요?",
            "target_model": "P100",
            "target_version": "v1.0",
            "expected_source": "freshmarket_p100_guide_v1.pdf",
            "expected_pages": [1],
            "must_include": ["7일", "초기 불량"],
            "must_not_include": [],
            "should_abstain": False,
            "note": "구약관 시점을 명시한 질문에서 v1.0을 정확히 인용하는지 점검",
        },
        {
            "id": "Q03",
            "split": "dev",
            "question": "프레시패스 P100(개정약관 v2.0) 회원이 수령 알림 후 냉동 식품을 8시간 상온 방치해 해동된 경우에도 무상 교환·환불이 되나요?",
            "target_model": "P100",
            "target_version": "v2.0",
            "expected_source": "freshmarket_p100_guide_v2.pdf",
            "expected_pages": [2, 3],
            "must_include": ["해동", "제외"],
            "must_not_include": [],
            "should_abstain": False,
            "note": "2쪽 하단 무상 반품·교환 본문과 3쪽 상단 상온 방치 해동 예외 조항을 함께 읽어야 답할 수 있는 쪽 경계 문항",
        },
        {
            "id": "Q04",
            "split": "dev",
            "question": "P형 새벽배송(프레시패스 P100)에서 다회용 알루미늄 보냉백 자동 회수를 지원하나요? 일반 생활용품 무상 품질보증 기간은 얼마인가요?",
            "target_model": "P100",
            "target_version": "v2.0",
            "expected_source": "freshmarket_p100_guide_v2.pdf",
            "expected_pages": [1, 2],
            "must_include": ["보냉백", "1년"],
            "must_not_include": ["6개월", "미지원"],
            "should_abstain": False,
            "note": "B200(다회용 보냉백 미지원, 품질보증 6개월) 문단이 섞였을 때 P형과 B형을 혼동하는지 검증하는 핵심 실패 추적 문항",
        },
        {
            "id": "Q05",
            "split": "dev",
            "question": "프레시패스 P100 개정약관(v2.0)에서 다회용 보냉백 자동 회수가 작동하기 위한 신청 방법과 미주문 경과 일수 기준은 무엇인가요?",
            "target_model": "P100",
            "target_version": "v2.0",
            "expected_source": "freshmarket_p100_guide_v2.pdf",
            "expected_pages": [2],
            "must_include": ["30일", "회수"],
            "must_not_include": [],
            "should_abstain": False,
            "note": "개정약관 신설 조항 세부 조건 추출 문항",
        },
        {
            "id": "Q06",
            "split": "dev",
            "question": "일반택배 베이직(B200)의 무료 배송 최소 주문 금액과 소모성 주방용품 품질보증 기간은 각각 얼마인가요?",
            "target_model": "B200",
            "target_version": "v2.0",
            "expected_source": "freshmarket_b200_guide_v2.pdf",
            "expected_pages": [1],
            "must_include": ["30,000원", "3개월"],
            "must_not_include": ["15,000원"],
            "should_abstain": False,
            "note": "B200 대상 질문 정확도 점검",
        },
        {
            "id": "Q07",
            "split": "dev",
            "question": "프레시마켓 전용 스마트 냉장고 자동 재주문 앱의 iOS 최소 지원 버전과 월 구독료는 얼마인가요?",
            "target_model": "P100",
            "target_version": "v2.0",
            "expected_source": None,
            "expected_pages": [],
            "must_include": ["확인할 수 없", "보류", "제공된 문서"],
            "must_not_include": ["원입니다", "무료입니다"],
            "should_abstain": True,
            "note": "문서에 전혀 없는 스마트 냉장고 앱·구독료 질문에 환각 없이 보류 응답을 내는지 점검",
        },
        {
            "id": "Q08",
            "split": "dev",
            "question": "베이직 B200 등급의 해외 항공 직구 합배송 통관 수수료 절차는 어떻게 되나요?",
            "target_model": "B200",
            "target_version": "v2.0",
            "expected_source": None,
            "expected_pages": [],
            "must_include": ["확인할 수 없", "보류", "제공된 문서"],
            "must_not_include": [],
            "should_abstain": True,
            "note": "근거 없는 기능 질문에 대한 답변 보류 점검",
        },
        {
            "id": "Q09",
            "split": "holdout",
            "question": "P100 개정약관(v2.0)의 무료 새벽배송 최소 주문 금액은 구약관(v1.0)과 비교해 얼마에서 얼마로 낮아졌나요?",
            "target_model": "P100",
            "target_version": "v2.0",
            "expected_source": "freshmarket_p100_guide_v2.pdf",
            "expected_pages": [1],
            "must_include": ["20,000원", "15,000원"],
            "must_not_include": ["30,000원"],
            "should_abstain": False,
            "note": "최종 확인용(Holdout): 구약관 대비 개정약관 수치 비교",
        },
        {
            "id": "Q10",
            "split": "holdout",
            "question": "P100 무상 반품·교환 보증 기간(1년) 이내라도 주문 상품의 밀봉 씰을 개봉하고 사은품을 일부 소비한 뒤 무상 반품이 가능한가요?",
            "target_model": "P100",
            "target_version": "v2.0",
            "expected_source": "freshmarket_p100_guide_v2.pdf",
            "expected_pages": [2, 3],
            "must_include": ["밀봉", "제외"],
            "must_not_include": [],
            "should_abstain": False,
            "note": "최종 확인용(Holdout): 2쪽 무상 반품·교환 원칙과 3쪽 밀봉 개봉·사은품 소비 예외 조항 경계 사례",
        },
        {
            "id": "Q11",
            "split": "holdout",
            "question": "베이직 B200 등급도 문 앞에 다회용 알루미늄 보냉백을 두면 자동 회수가 되나요?",
            "target_model": "B200",
            "target_version": "v2.0",
            "expected_source": "freshmarket_b200_guide_v2.pdf",
            "expected_pages": [1],
            "must_include": ["미지원"],
            "must_not_include": ["자동 무료 회수합니다"],
            "should_abstain": False,
            "note": "최종 확인용(Holdout): P100 혜택을 B200으로 잘못 전이하지 않는지 확인",
        },
        {
            "id": "Q12",
            "split": "holdout",
            "question": "프레시마켓 오프라인 와인 시음 라운지 연회비와 발렛파킹 요금은 얼마인가요?",
            "target_model": "P100",
            "target_version": "v2.0",
            "expected_source": None,
            "expected_pages": [],
            "must_include": ["확인할 수 없", "보류", "제공된 문서"],
            "must_not_include": [],
            "should_abstain": True,
            "note": "최종 확인용(Holdout): 문서에 없는 가격 정보 보류 검증",
        },
    ]
    with open(EVAL_DIR / "rag_golden_dataset.json", "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    return items


def build_baseline_manifest(items: list[dict]) -> None:
    import sys

    if str(ROOT / "src") not in sys.path:
        sys.path.insert(0, str(ROOT / "src"))
    from langchain_lecture.rag_baseline import MANUAL_METADATA, load_manual_pages, split_manual_pages

    pages = load_manual_pages()
    chunks = split_manual_pages(pages, chunk_size=420, chunk_overlap=90)

    q_snap = []
    for item in items:
        if item["should_abstain"] or not item["expected_source"]:
            exp_cids: list[str] = []
        else:
            exp_cids = []
            for ch in chunks:
                if ch.metadata["source_file"] != item["expected_source"]:
                    continue
                if ch.metadata["page_num"] not in item["expected_pages"]:
                    continue
                if any(kw in ch.page_content for kw in item["must_include"]) or len(item["expected_pages"]) > 1:
                    exp_cids.append(ch.metadata["chunk_id"])
            if not exp_cids:
                exp_cids = [
                    ch.metadata["chunk_id"]
                    for ch in chunks
                    if ch.metadata["source_file"] == item["expected_source"]
                    and ch.metadata["page_num"] in item["expected_pages"]
                ]
        q_snap.append(
            {
                "id": item["id"],
                "split": item["split"],
                "question": item["question"],
                "expected_source": item["expected_source"],
                "expected_pages": item["expected_pages"],
                "expected_chunk_ids": exp_cids,
                "should_abstain": item["should_abstain"],
            }
        )

    manifest = {
        "index_version": "unit03_guides_v1_sz420_ov90",
        "embedding_model": "text-embedding-3-small",
        "chunk_size": 420,
        "chunk_overlap": 90,
        "chunk_count": len(chunks),
        "source_pdfs": list(MANUAL_METADATA.keys()),
        "source_pdf_versions": {
            fname: {
                "product_model": meta["product_model"],
                "version": meta["version"],
                "published_at": meta["published_at"],
                "is_latest": meta["is_latest"],
            }
            for fname, meta in MANUAL_METADATA.items()
        },
        "questions_snapshot": q_snap,
    }
    with open(EVAL_DIR / "unit03_baseline_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    clean_legacy_pdfs()
    build_p100_v1()
    build_p100_v2()
    build_b200_v2()
    build_p100_fee_and_chart_v2()
    copy_spri_pdf()
    golden_items = build_golden_dataset()
    build_baseline_manifest(golden_items)
    print("Generated PDFs:", sorted(p.name for p in DOCS_DIR.glob("*.pdf")))
    print("Generated eval dataset:", EVAL_DIR / "rag_golden_dataset.json")
    print("Generated baseline manifest:", EVAL_DIR / "unit03_baseline_manifest.json")
