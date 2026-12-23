#!/usr/bin/env python3
"""일차별 정규 8시간 시수 예산 · MP 정규 편입 · 단원/과정 총합 자동 검증 스크립트.

검증 항목:
1. docs/curriculum.md 단원별 표 합계 및 전반부(336.0h) · 후반부(264.0h) · Unit 15 특별(24.0h 별도) 정합성
2. 전 정규 단원(Unit 01~06 및 후반부 수업 순서) HTML 강의·MP 정규 시수 합계 == 단원 배정 시수
3. 중점 정렬 7개 단원(Unit 01, 05, 06, 07, 09, 10, 11)의 일차별 예산표(data-schedule-budget) 및 단일 일차 배지 합계 <= 8.0h (초과 일수 0일)
4. 중점 정렬 7개 단원 HTML 배지 시수 ↔ docs/slides-spec/**/*.json 배지 시수 1:1 정합성

사용법:
    uv run python scripts/check_schedule_budget.py
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import sys

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
SPEC_DIR = ROOT / "docs" / "slides-spec"
CURRICULUM_MD = ROOT / "docs" / "curriculum.md"

DAILY_CAP = 8.0
EPS = 1e-6


@dataclass(frozen=True)
class UnitSpec:
    unit_id: str
    phase: str  # "pre-mid" | "post-mid"
    start_day: int
    end_day: int
    target_hours: float
    curriculum_day_token: str
    require_daily_table: bool = False
    index_supplemental_hours: float = 0.0  # e.g., Unit 04 index-declared 4h parallel lab/MP-06 block


REGULAR_UNITS: list[UnitSpec] = [
    UnitSpec("unit-01", "pre-mid", 1, 7, 56.0, "1~7일", require_daily_table=True),
    UnitSpec("unit-02", "pre-mid", 8, 13, 48.0, "8~13일"),
    UnitSpec("unit-03", "pre-mid", 14, 24, 88.0, "14~24일"),
    UnitSpec("unit-04", "pre-mid", 25, 32, 64.0, "25~32일", index_supplemental_hours=4.0),
    UnitSpec("unit-05", "pre-mid", 33, 39, 56.0, "33~39일", require_daily_table=True),
    UnitSpec("unit-06", "pre-mid", 40, 42, 24.0, "40~42일", require_daily_table=True),
    UnitSpec("unit-07", "post-mid", 53, 55, 24.0, "53~55일", require_daily_table=True),
    UnitSpec("unit-08", "post-mid", 56, 60, 40.0, "56~60일", require_daily_table=True),
    UnitSpec("unit-09", "post-mid", 61, 64, 32.0, "61~64일", require_daily_table=True),
    UnitSpec("unit-10", "post-mid", 65, 65, 8.0, "65일", require_daily_table=True),
    UnitSpec("unit-11", "post-mid", 66, 68, 24.0, "66~68일"),
    UnitSpec("unit-12", "post-mid", 69, 72, 32.0, "69~72일", require_daily_table=True),
    UnitSpec("unit-13", "post-mid", 73, 78, 48.0, "73~78일", require_daily_table=True),
    UnitSpec("unit-14", "post-mid", 79, 85, 56.0, "79~85일", require_daily_table=True),
]

# Unit 07~10의 00강(index.html)은 모두 무코드 개념 지도(정규 0h)로 운영한다.
INTRO_LAB = ""


ELECTIVE_MARKERS = (
    "선택 심화",
    "선택 트랙",
    "선택 확장",
    "스터디/프로젝트 선택",
)


def parse_regular_hours_from_badge(text: str, is_mp: bool, is_elective: bool) -> float:
    """배지 문자열에서 정규 수업 시수(시간)를 추출한다."""
    if is_elective:
        return 0.0
    m = re.search(r"정규(?:\s*핵심)?(?:\s*필수)?\s*(\d+(?:\.\d+)?)\s*(?:시간|h)\b", text)
    if m:
        return float(m.group(1))
    if is_mp:
        # MP는 '정규 X시간/Xh'가 명시된 경우만 정규 시수에 편입된 것으로 집계한다.
        return 0.0
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:시간|h)\b", text)
    if m:
        return float(m.group(1))
    return 0.0


def parse_day_range(text: str) -> tuple[int, int] | None:
    """배지 문자열에서 일차 또는 일차 범위를 추출한다."""
    m = re.search(r"(\d+)\s*~\s*(\d+)\s*일차", text)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.search(r"(\d+)\s*일차", text)
    if m:
        d = int(m.group(1))
        return d, d
    return None


def check_curriculum_md(errors: list[str]) -> None:
    """docs/curriculum.md의 단원 시수 표와 총합을 검증한다."""
    text = CURRICULUM_MD.read_text(encoding="utf-8")

    # 1) 전반부/후반부 정규 합계 확인
    pre_total = sum(u.target_hours for u in REGULAR_UNITS if u.phase == "pre-mid")
    post_total = sum(u.target_hours for u in REGULAR_UNITS if u.phase == "post-mid")
    if abs(pre_total - 336.0) > EPS:
        errors.append(f"[CURRICULUM] 전반부 정규 합계 불일치: {pre_total:.1f}h != 336.0h")
    if abs(post_total - 264.0) > EPS:
        errors.append(f"[CURRICULUM] 후반부 정규 합계 불일치: {post_total:.1f}h != 264.0h")

    # 2) Unit 15 특별 심화 24h 별도 표기 확인
    if "Unit 15 (Special)" not in text or "43일차 · 8h" not in text or "86~87일차 · 16h" not in text:
        errors.append("[CURRICULUM] Unit 15 (Special) 별도 24h(43일차 8h + 86~87일차 16h) 표기 누락")

    # 3) 각 정규 단원 섹션의 제목 시수 vs 테이블 합계 검증 (## 또는 ### 경계까지)
    section_pattern = re.compile(r"^#{2,3}\s+([^\n]+)$", re.MULTILINE)
    matches = list(section_pattern.finditer(text))
    sections_by_day: dict[str, tuple[str, str]] = {}
    for idx, m in enumerate(matches):
        if not m.group(0).startswith("### "):
            continue
        heading = m.group(1).strip()
        body_start = m.end()
        body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        body = text[body_start:body_end]
        day_m = re.match(r"(\d+(?:~\d+)?일)\s*·", heading)
        if day_m:
            sections_by_day[day_m.group(1)] = (heading, body)

    for u in REGULAR_UNITS:
        if u.curriculum_day_token not in sections_by_day:
            errors.append(f"[CURRICULUM] {u.unit_id} ({u.curriculum_day_token}) 섹션 누락")
            continue
        heading, body = sections_by_day[u.curriculum_day_token]
        hm = re.search(r"·\s*(\d+(?:\.\d+)?)\s*시간", heading)
        if not hm:
            errors.append(f"[CURRICULUM] {u.unit_id} 제목에서 시수 파싱 실패: {heading}")
            continue
        heading_hours = float(hm.group(1))
        if abs(heading_hours - u.target_hours) > EPS:
            errors.append(
                f"[CURRICULUM] {u.unit_id} 제목 시수 불일치: {heading_hours:.1f}h != {u.target_hours:.1f}h"
            )

        # 마크다운 테이블의 두 번째 열(시수) 합산
        table_sum = 0.0
        for line in body.splitlines():
            s = line.strip()
            if not s.startswith("|") or s.startswith("|---") or "| 시수 |" in s:
                continue
            cols = [c.strip() for c in s.strip("|").split("|")]
            if len(cols) < 2:
                continue
            hour_cell = cols[1]
            cm = re.search(r"(\d+(?:\.\d+)?)\s*시간", hour_cell)
            if cm:
                table_sum += float(cm.group(1))
        if abs(table_sum - u.target_hours) > EPS:
            errors.append(
                f"[CURRICULUM] {u.unit_id} 테이블 시수 합계 불일치: {table_sum:.1f}h != {u.target_hours:.1f}h"
            )


def check_daily_budget_table(u: UnitSpec, index_path: Path, errors: list[str]) -> dict[int, float]:
    """index.html의 data-schedule-budget 일차별 예산표를 파싱·검증한다."""
    soup = BeautifulSoup(index_path.read_text(encoding="utf-8"), "html.parser")
    table = soup.find("table", attrs={"data-schedule-budget": u.unit_id})
    if table is None:
        errors.append(f"[DAILY_TABLE] {index_path.relative_to(ROOT)}에 data-schedule-budget='{u.unit_id}' 표 누락")
        return {}

    day_totals: dict[int, float] = {}
    for tr in table.select("tbody tr"):
        tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
        if len(tds) < 3:
            continue
        dm = re.search(r"(\d+)\s*일차", tds[0])
        tm = re.search(r"(\d+(?:\.\d+)?)\s*(?:h|시간)", tds[2])
        if not dm or not tm:
            errors.append(f"[DAILY_TABLE] {u.unit_id} 행 파싱 실패: {tds}")
            continue
        day = int(dm.group(1))
        stated_total = float(tm.group(1))
        # 구성 열 안의 (Xh) 항목 합계 검산
        item_hours = [float(x) for x in re.findall(r"\((\d+(?:\.\d+)?)\s*h\)", tds[1])]
        if item_hours:
            item_sum = sum(item_hours)
            if abs(item_sum - stated_total) > EPS:
                errors.append(
                    f"[DAILY_TABLE] {u.unit_id} {day}일차 항목 합계({item_sum:.1f}h) != 표기 합계({stated_total:.1f}h): {tds[1]}"
                )
        if day in day_totals:
            errors.append(f"[DAILY_TABLE] {u.unit_id} {day}일차 중복")
        if stated_total > DAILY_CAP + EPS:
            errors.append(
                f"[DAILY_CAP_EXCEEDED] {u.unit_id} {day}일차 정규 배정 {stated_total:.1f}h > {DAILY_CAP:.1f}h"
            )
        day_totals[day] = stated_total

    expected_days = list(range(u.start_day, u.end_day + 1))
    missing_days = [d for d in expected_days if d not in day_totals]
    extra_days = [d for d in day_totals if d not in expected_days]
    if missing_days:
        errors.append(f"[DAILY_TABLE] {u.unit_id} 누락 일차: {missing_days}")
    if extra_days:
        errors.append(f"[DAILY_TABLE] {u.unit_id} 범위 외 일차: {extra_days}")
    table_total = sum(day_totals.values())
    if abs(table_total - u.target_hours) > EPS:
        errors.append(
            f"[DAILY_TABLE] {u.unit_id} 일차별 합계({table_total:.1f}h) != 단원 목표({u.target_hours:.1f}h)"
        )
    return day_totals


def check_unit(u: UnitSpec, errors: list[str]) -> tuple[float, int]:
    """단원 HTML 페이지와 슬라이드 명세 JSON의 시수 및 일일 상한을 검증한다."""
    unit_dir = WEB_DIR / u.phase / u.unit_id
    index_path = unit_dir / "index.html"
    if not index_path.exists():
        errors.append(f"[MISSING_INDEX] {index_path.relative_to(ROOT)}")
        return 0.0, 0

    expected_days_count = u.end_day - u.start_day + 1
    if abs(expected_days_count * DAILY_CAP - u.target_hours) > EPS:
        errors.append(
            f"[UNIT_DAYS_MISMATCH] {u.unit_id}: {expected_days_count}일 × {DAILY_CAP}h != {u.target_hours}h"
        )

    # Unit 04 등 index.html에 명시된 별도 실습 블록 확인
    if u.index_supplemental_hours > 0:
        idx_text = index_path.read_text(encoding="utf-8")
        if "MP-06" not in idx_text or "4h" not in idx_text:
            errors.append(f"[UNIT_SUPPLEMENTAL] {u.unit_id} index.html에서 보충 실습 4h 근거 확인 실패")

    total_regular = u.index_supplemental_hours
    single_day_sums: dict[int, float] = {}
    over_cap_days = 0

    pages = unit_dir.glob("*.html")
    for html_path in sorted(pages):
        if html_path.name == "index.html" and html_path.relative_to(WEB_DIR).as_posix() != INTRO_LAB:
            continue
        soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "html.parser")
        meta = soup.find("div", class_="lesson-meta")
        if meta is None:
            errors.append(f"[MISSING_META] {html_path.relative_to(ROOT)}")
            continue
        badges = [b.get_text(" ", strip=True) for b in meta.find_all("span", class_="badge")]
        if len(badges) < 2:
            errors.append(f"[SHORT_META] {html_path.relative_to(ROOT)}: {badges}")
            continue

        joined_head = " | ".join(badges[:3])
        is_mp = html_path.name.startswith("mp")
        is_elective = any(marker in joined_head for marker in ELECTIVE_MARKERS)
        hours = parse_regular_hours_from_badge(badges[1], is_mp=is_mp, is_elective=is_elective)
        total_regular += hours

        # 단일 일차(범위가 아닌) 배정 누적 검산 (중점 정렬 7개 단원)
        day_range = parse_day_range(badges[0]) or parse_day_range(badges[1])
        if u.require_daily_table and hours > 0 and day_range is not None:
            d_start, d_end = day_range
            if u.phase == "post-mid" and not (u.start_day <= d_start <= d_end <= u.end_day):
                errors.append(f"[BADGE_RANGE] {html_path.name}: {d_start}~{d_end}일차")
            if d_start == d_end:
                single_day_sums[d_start] = single_day_sums.get(d_start, 0.0) + hours

        # 슬라이드 명세 JSON과 정규 시수 1:1 대조 (중점 정렬 7개 단원)
        if u.require_daily_table:
            spec_path = SPEC_DIR / html_path.relative_to(WEB_DIR).with_suffix(".json")
            if not spec_path.exists():
                errors.append(f"[MISSING_SPEC] {spec_path.relative_to(ROOT)}")
            else:
                spec = json.loads(spec_path.read_text(encoding="utf-8"))
                spec_badges = " | ".join(
                    str(spec.get(k) or "") for k in ("unit_badge", "time_badge", "elective_badge")
                )
                spec_elective = any(marker in spec_badges for marker in ELECTIVE_MARKERS)
                spec_hours = parse_regular_hours_from_badge(
                    str(spec.get("time_badge") or ""), is_mp=is_mp, is_elective=spec_elective
                )
                if abs(spec_hours - hours) > EPS:
                    errors.append(
                        f"[SLIDE_SPEC_MISMATCH] {html_path.relative_to(ROOT)}: "
                        f"HTML={hours:.1f}h vs SPEC={spec_hours:.1f}h "
                        f"(HTML='{badges[1]}', SPEC='{spec.get('time_badge')}')"
                    )

    if abs(total_regular - u.target_hours) > EPS:
        errors.append(
            f"[UNIT_TOTAL_MISMATCH] {u.unit_id}: 파싱 정규 합계 {total_regular:.1f}h != 목표 {u.target_hours:.1f}h"
        )

    if u.require_daily_table:
        day_totals = check_daily_budget_table(u, index_path, errors)
        for day, h_sum in sorted(day_totals.items()):
            if h_sum > DAILY_CAP + EPS:
                over_cap_days += 1
        # 단일 일차 배지 합계가 8.0h를 초과하는지 추가 검사 (중점 조정 일차 포함)
        # 참고: Unit 05 35·36일차처럼 기존 미소유 강의(05~09)가 걸쳐 표기된 날은 예산표가 경계 분할을 명시하므로
        # 본 작업에서 직접 정렬한 일차(37~39, 40~42, 57~58, 61~65, 73, 85) 및 모든 MP 일차는 단일 배지 합계도 엄격 검사
        strict_single_days = {37, 38, 39, 40, 41, 42, 57, 58, 61, 62, 64, 65, 73, 85}
        for day, h_sum in sorted(single_day_sums.items()):
            if (day in strict_single_days or u.phase == "post-mid") and h_sum > DAILY_CAP + EPS:
                over_cap_days += 1
                errors.append(
                    f"[BADGE_DAILY_CAP_EXCEEDED] {u.unit_id} {day}일차 단일일차 배지 합계 {h_sum:.1f}h > {DAILY_CAP:.1f}h"
                )

    return total_regular, over_cap_days


def check_unit15_special(errors: list[str]) -> float:
    """Unit 15 (Special) 24시간 별도 워크숍 시수를 확인한다."""
    unit15_dir = WEB_DIR / "post-mid" / "unit-15"
    total = 0.0
    for html_path in sorted(unit15_dir.glob("*.html")):
        if html_path.name == "index.html":
            continue
        soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "html.parser")
        meta = soup.find("div", class_="lesson-meta")
        if not meta:
            continue
        badges = [b.get_text(" ", strip=True) for b in meta.find_all("span", class_="badge")]
        if len(badges) >= 2:
            total += parse_regular_hours_from_badge(badges[1], is_mp=False, is_elective=False)
    if abs(total - 24.0) > EPS:
        errors.append(f"[UNIT15_SPECIAL] Unit 15 특별 심화 시수 합계 {total:.1f}h != 24.0h")
    return total


def check_post_mid_order(errors: list[str]) -> None:
    """목차·슬라이드 순서와 수업별 시수, 부록 및 프로젝트 전용 자료의 경계를 검증한다."""
    nav = (WEB_DIR / "assets/js/app.js").read_text(encoding="utf-8")
    paths = re.findall(r'path: "/(post-mid/unit-[^"]+\.html)"', nav)
    files = {p.relative_to(WEB_DIR).as_posix() for p in (WEB_DIR / "post-mid").glob("unit-*/*.html")}
    if set(paths) != files or len(paths) != len(files):
        errors.append(f"[NAV] 중복 또는 누락 {set(paths) ^ files}")
    guide = BeautifulSoup((WEB_DIR / "post-mid/reading-guide.html").read_text(encoding="utf-8"), "html.parser")
    guide_order = [a["href"].replace("./", "post-mid/", 1) for a in guide.select("table a[href^='./unit-']") if "unit-15/" not in a["href"]]
    appendix = BeautifulSoup((WEB_DIR / "appendix-d/index.html").read_text(encoding="utf-8"), "html.parser")
    electives = [a["href"][3:] for a in appendix.select("a[href^='../post-mid/unit-']")]
    if len(electives) != 6 or len(set(electives)) != 6 or set(electives) - files:
        errors.append("[APPENDIX] 부록 D 여섯 실습의 경로를 확인하세요.")
    regular = [p for p in paths if "unit-15/" not in p and p not in electives]
    # 43일차 중간 프로젝트만 MP-09 직후에 읽고, DayPilot은 CI/CD 이후에 시작한다.
    project = [a["href"].replace("./", "post-mid/", 1) for a in guide.select("table a[href^='./unit-15/']")]
    course = re.findall(r'path: "/((?:pre|post)-mid/unit-[^"]+\.html)"', nav)
    mp09 = next((i for i, path in enumerate(course) if path.startswith("pre-mid/unit-06/mp09-")), -1)
    expected = project[:5] + guide_order + project[5:]
    if (len(project) != 13 or mp09 < 0 or course[mp09 + 1:mp09 + 1 + len(expected)] != expected
            or guide_order != regular):
        errors.append("[NAV] 정규 수업 순서와 후반부 학습 가이드가 다릅니다.")
    if [p for p in paths if p in electives] != electives:
        errors.append("[NAV] 부록 D의 실습 순서와 메뉴가 다릅니다.")
    sequence = [(Path(p).parent.name, Path(p).stem.split("-")[0]) for p in regular]
    bridge = [
        ("unit-07", "07"),
        *(("unit-08", n) for n in ("index", "01", "02", "03", "04", "05", "06", "mp10", "07", "08", "09")),
        *(("unit-09", n) for n in ("index", "01", "02", "03", "04", "05", "06", "07", "mp11")),
        *(("unit-10", n) for n in ("index", "01", "02", "03")),
    ]
    if not any(sequence[i:i+len(bridge)] == bridge for i in range(len(sequence))):
        errors.append("[NAV] 도구·MCP → 컨텍스트·하네스 → 루프·멀티에이전트 → Deep Agents 순서를 확인하세요.")
    if sequence[-5:] != [("unit-14", n) for n in ("07", "08", "09", "10", "11")]:
        errors.append("[NAV] API 테스트 → 모니터링 → 회귀 검사 → GitHub Actions 순서를 확인하세요.")
    elapsed = 0.0
    for path in paths:
        if path not in files or (path.endswith("/index.html") and path != INTRO_LAB):
            continue
        spec_path = SPEC_DIR / Path(path).with_suffix(".json")
        if not spec_path.exists():
            errors.append(f"[SPEC] 누락 {spec_path}")
            continue
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        label = " ".join(spec.get(k) or "" for k in ("unit_badge", "time_badge", "elective_badge"))
        optional = path in electives or "/ui-" in path
        if optional != any(marker in label for marker in ELECTIVE_MARKERS):
            errors.append(f"[ELECTIVE] {path} 선택 표시 불일치")
        if path not in regular:
            continue
        unit = Path(path).parent.name
        slot = next(u for u in REGULAR_UNITS if u.unit_id == unit)
        hours = parse_regular_hours_from_badge(spec["time_badge"], Path(path).name.startswith("mp"), False)
        if hours <= 0 or elapsed < 8 * (slot.start_day - 53) or elapsed + hours > 8 * (slot.end_day - 52):
            errors.append(f"[ORDER] {path} {elapsed}h 시점의 {hours}h 배정 오류")
        expected = (53 + math.floor(elapsed / DAILY_CAP), 52 + math.ceil((elapsed + hours) / DAILY_CAP))
        html = BeautifulSoup((WEB_DIR / path).read_text(encoding="utf-8"), "html.parser")
        meta = " ".join(b.get_text(" ", strip=True) for b in html.select(".lesson-meta .badge")[:2])
        if parse_day_range(label) != expected or parse_day_range(meta) != expected:
            errors.append(f"[DAYS] {path} 시간표={expected}, 웹={parse_day_range(meta)}, 슬라이드={parse_day_range(label)}")
        elapsed += hours
    if elapsed != 264 or not regular or not regular[-1].startswith("post-mid/unit-14/11-"):
        errors.append(f"[ORDER] 정규 시간과 CI/CD 마지막 강의를 확인하세요 ({elapsed}h).")


def main() -> int:
    errors: list[str] = []
    check_curriculum_md(errors)

    pre_sum = 0.0
    post_sum = 0.0
    total_over_cap_days = 0

    print("=== 일차별 정규 8시간 시수 예산 검증 결과 ===")
    for u in REGULAR_UNITS:
        parsed, over_days = check_unit(u, errors)
        total_over_cap_days += over_days
        if u.phase == "pre-mid":
            pre_sum += parsed
        else:
            post_sum += parsed
        days_cnt = u.end_day - u.start_day + 1
        mark = "✅" if abs(parsed - u.target_hours) <= EPS and over_days == 0 else "❌"
        daily_tag = " [일차별 8.0h표 검증]" if u.require_daily_table else ""
        print(
            f"  {mark} {u.unit_id:8s} ({u.phase:8s} · {u.start_day:2d}~{u.end_day:2d}일차, {days_cnt:2d}일): "
            f"정규 {parsed:5.1f}h / 목표 {u.target_hours:5.1f}h (일평균 {parsed / days_cnt:4.1f}h){daily_tag}"
        )

    unit15_hours = check_unit15_special(errors)
    check_post_mid_order(errors)

    if abs(pre_sum - 336.0) > EPS:
        errors.append(f"[PHASE_SUM] 전반부 합계 {pre_sum:.1f}h != 336.0h")
    if abs(post_sum - 264.0) > EPS:
        errors.append(f"[PHASE_SUM] 후반부 합계 {post_sum:.1f}h != 264.0h")

    print("-" * 72)
    print(f"전반부 정규 합계 : {pre_sum:5.1f}h / 336.0h (42일 × 8.0h)")
    print(f"후반부 정규 합계 : {post_sum:5.1f}h / 264.0h (33일 × 8.0h)")
    print(f"정규 수업 총합   : {pre_sum + post_sum:5.1f}h / 600.0h (75일 × 8.0h)")
    print(f"Unit 15 특별 심화: {unit15_hours:5.1f}h /  24.0h (프로젝트 킥오프 별도 편성)")
    print(f"일일 8.0h 초과일 : {total_over_cap_days}일 | 오류 건수: {len(errors)}건")

    if errors:
        print("\n[검증 실패 상세]")
        for err in errors:
            print("  ❌", err)
        return 1

    print("\n✅ 모든 단원 시수 예산, MP 정규 편입, 일일 8.0h 상한 및 슬라이드 명세 정합성 검증을 통과했습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
