#!/usr/bin/env python3
"""16:9 웹 강의 슬라이드 품질 · 정합성 · SVG 애니메이션 · #TODO 전환 검증기.

사용법:
    uv run python scripts/validate_slides.py --unit unit-01,unit-02 --strict
    uv run python scripts/validate_slides.py --all --strict
"""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
SPEC_ROOT = ROOT / "docs" / "slides-spec"
SLIDES_ROOT = WEB_DIR / "slides"


class TagBalanceChecker(HTMLParser):
    TRACKED = {"section", "div", "aside", "pre", "table", "header", "footer", "main"}

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.TRACKED:
            self.stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in self.TRACKED:
            if not self.stack or self.stack[-1] != tag:
                self.errors.append(f"Mismatched </{tag}> (top={self.stack[-1] if self.stack else None})")
            else:
                self.stack.pop()


def strip_md(s: str) -> str:
    return re.sub(r"[`*_]", "", str(s or "")).strip()


def expected_pages(units_filter: set[str] | None) -> list[Path]:
    pages: list[Path] = []
    for sec in ("pre-mid", "post-mid", "appendix"):
        for p in sorted((WEB_DIR / sec).rglob("*.html")):
            if p.name == "reading-guide.html":
                continue
            rel = p.relative_to(WEB_DIR).as_posix()
            parts = Path(rel).parts
            unit = "appendix" if parts[0] == "appendix" else parts[1]
            if units_filter and unit not in units_filter:
                continue
            pages.append(p)
    return pages


def extract_page_svgs(html_text: str) -> list[str]:
    return sorted(
        {
            Path(m.group(1)).name
            for m in re.finditer(r'src="([^"]+\.svg)"', html_text)
        }
    )


def extract_student_nb(html_text: str) -> str | None:
    m = re.search(r"((?:appendix/)?notebooks-student/[^<\s\"']+\.ipynb)", html_text)
    return m.group(1) if m else None


def main() -> int:
    parser = argparse.ArgumentParser(description="웹 강의 슬라이드 품질 게이트")
    parser.add_argument("--unit", help="쉼표 구분 단원 필터 (예: unit-01,unit-02 또는 appendix)")
    parser.add_argument("--all", action="store_true", help="전체 212개 대상 강의 검증")
    parser.add_argument("--strict", action="store_true", help="오류 또는 경고 시 exit 1")
    args = parser.parse_args()

    units_filter = {u.strip() for u in args.unit.split(",") if u.strip()} if args.unit and not args.all else None
    targets = expected_pages(units_filter)

    errors: list[str] = []
    warnings: list[str] = []
    total_slides = 0

    for page in targets:
        rel = page.relative_to(WEB_DIR).as_posix()
        spec_path = SPEC_ROOT / (rel[:-5] + ".json")
        slide_html_path = SLIDES_ROOT / rel
        is_index = page.name == "index.html"

        if not spec_path.exists():
            errors.append(f"[MISSING_SPEC] {spec_path.relative_to(ROOT)}")
            continue
        if not slide_html_path.exists():
            errors.append(f"[MISSING_HTML] {slide_html_path.relative_to(ROOT)}")
            continue

        try:
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"[INVALID_JSON] {spec_path.relative_to(ROOT)}: {exc}")
            continue

        if spec.get("rel_path", "").lstrip("/") != rel:
            errors.append(f"[REL_PATH_MISMATCH] {spec_path.relative_to(ROOT)}: got {spec.get('rel_path')} != {rel}")

        slides = spec.get("slides", [])
        total_slides += len(slides)
        min_slides = 6 if is_index else 8
        if len(slides) < min_slides or len(slides) > 16:
            errors.append(f"[SLIDE_COUNT] {rel}: {len(slides)} slides (expected {min_slides}..16)")

        if not slides:
            continue
        if slides[0].get("kind") != "cover":
            errors.append(f"[FIRST_NOT_COVER] {rel}")
        if slides[-1].get("kind") != "summary":
            errors.append(f"[LAST_NOT_SUMMARY] {rel}")

        page_txt = page.read_text(encoding="utf-8")
        page_svgs = extract_page_svgs(page_txt)
        deck_svgs: set[str] = set()
        has_todo_slide = False

        for s_idx, s in enumerate(slides, 1):
            kind = s.get("kind")
            notes = s.get("speaker_notes", "")
            notes_str = "\n".join(notes) if isinstance(notes, list) else str(notes)
            if len(strip_md(notes_str)) < 50:
                errors.append(f"[SHORT_NOTES] {rel}#slide-{s_idx}: speaker_notes < 50 chars")

            if kind == "visual":
                svg_ref = s.get("svg", "")
                svg_name = Path(svg_ref).name
                deck_svgs.add(svg_name)
                disk_svg = WEB_DIR / "assets" / "images" / svg_name
                if not svg_name or not disk_svg.exists():
                    errors.append(f"[MISSING_SVG_ASSET] {rel}#slide-{s_idx}: {svg_ref}")

            elif kind == "code":
                tabs = s.get("agent_tabs") or [s]
                for t in tabs:
                    code_lines = (t.get("code") or "").rstrip("\n").splitlines()
                    if len(code_lines) > 22:
                        errors.append(f"[CODE_TOO_LONG] {rel}#slide-{s_idx}: {len(code_lines)} lines (>22)")
                    out_lines = (t.get("output") or "").rstrip("\n").splitlines()
                    if len(out_lines) > 14:
                        warnings.append(f"[OUTPUT_LONG] {rel}#slide-{s_idx}: {len(out_lines)} lines (>14)")

            elif kind == "todo":
                has_todo_slide = True
                if not s.get("todos"):
                    errors.append(f"[EMPTY_TODOS] {rel}#slide-{s_idx}")

            # 불릿 길이 과밀 방지
            all_bullets: list[str] = list(s.get("bullets", [])) + list(s.get("takeaways", []))
            for col in s.get("columns", []):
                if len(col.get("bullets", [])) > 5:
                    errors.append(f"[TOO_MANY_BULLETS] {rel}#slide-{s_idx}: {len(col['bullets'])} bullets (>5)")
                all_bullets.extend(col.get("bullets", []))
            for b in all_bullets:
                if len(strip_md(b)) > 140:
                    warnings.append(f"[LONG_BULLET] {rel}#slide-{s_idx}: {len(strip_md(b))} chars (>140)")

        missing_svgs = [sv for sv in page_svgs if sv not in deck_svgs]
        if missing_svgs:
            errors.append(f"[UNMAPPED_LESSON_SVG] {rel}: textbook SVGs missing from slides: {missing_svgs}")

        st_nb = extract_student_nb(page_txt)
        if not is_index and (st_nb or "/unit-12/" in f"/{rel}") and not has_todo_slide:
            errors.append(f"[MISSING_TODO_CUE_SLIDE] {rel} (student_nb={st_nb})")

        # 렌더링된 HTML 구조 및 상대 경로 실존 검사
        rendered = slide_html_path.read_text(encoding="utf-8")
        checker = TagBalanceChecker()
        checker.feed(rendered)
        if checker.errors or checker.stack:
            errors.append(f"[HTML_IMBALANCE] {rel}: errors={checker.errors}, unclosed={checker.stack}")

        for m in re.finditer(r'(?:href|src)="([^"]+)"', rendered):
            u = m.group(1)
            if u.startswith(("http://", "https://", "#", "javascript:", "data:")):
                continue
            clean = u.split("#")[0].split("?")[0]
            if not clean:
                continue
            # index.html 허브나 아직 미생성된 이웃 덱 링크는 --all 검증 시에만 체크
            target_p = (slide_html_path.parent / clean).resolve()
            if "slides/" in target_p.as_posix() and not args.all:
                continue
            if not target_p.exists():
                errors.append(f"[BROKEN_SLIDE_LINK] {rel}: {u}")

    print(
        f"Validated {len(targets)} target decks ({total_slides} slides) | "
        f"errors={len(errors)} | warnings={len(warnings)}"
    )
    for e in errors[:40]:
        print("  ❌", e)
    for w in warnings[:25]:
        print("  ⚠️", w)

    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
