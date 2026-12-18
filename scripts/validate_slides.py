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
    for sec in ("pre-mid", "post-mid", "appendix", "appendix-c"):
        for p in sorted((WEB_DIR / sec).rglob("*.html")):
            if p.name == "reading-guide.html":
                continue
            rel = p.relative_to(WEB_DIR).as_posix()
            parts = Path(rel).parts
            unit = parts[0] if parts[0] in ("appendix", "appendix-c") else parts[1]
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


def extract_solution_nb(html_text: str) -> str | None:
    m = re.search(
        r'class="badge badge-nb"[^>]*>[^<]*?((?:appendix/)?notebooks/[^<\s]+?\.ipynb)\s*<',
        html_text,
    )
    if not m:
        return None
    nb_rel = m.group(1).strip()
    if "~" in nb_rel or "*" in nb_rel:
        return None
    return nb_rel


def extract_code_symbols(code: str) -> list[str]:
    """슬라이드 코드 블록에서 공개 def/class 심볼 이름을 추출합니다."""
    syms = set(re.findall(r"^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)\s*\(", code, re.M))
    syms |= set(re.findall(r"^\s*class\s+([A-Za-z_]\w*)\b", code, re.M))
    return sorted(s for s in syms if not s.startswith("_"))


def build_lesson_symbol_corpus(page_txt: str, sol_nb_rel: str | None) -> str | None:
    """대응 완성본 노트북 코드 셀 + 웹 교재 본문 + 참조 앱(.py)을 합쳐 교차 검증 코퍼스를 구성합니다."""
    if not sol_nb_rel:
        return None
    nb_path = ROOT / sol_nb_rel
    if not nb_path.exists():
        return None
    try:
        nb_data = json.loads(nb_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    nb_code = "\n".join(
        "".join(c.get("source", []))
        for c in nb_data.get("cells", [])
        if c.get("cell_type") == "code"
    )
    app_parts: list[str] = []
    for app_m in re.finditer(r"((?:appendix/)?apps(?:-student)?/[A-Za-z0-9_./-]+\.py)", page_txt):
        app_path = ROOT / app_m.group(1)
        if app_path.exists():
            app_parts.append(app_path.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join([nb_code, page_txt, *app_parts])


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
    total_code_symbols = 0
    matched_code_symbols = 0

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
        max_slides = 14 if is_index else 18
        if len(slides) < min_slides or len(slides) > max_slides:
            errors.append(f"[SLIDE_COUNT] {rel}: {len(slides)} slides (expected {min_slides}..{max_slides})")

        if not slides:
            continue
        first_kind = slides[0].get("kind") or slides[0].get("type")
        last_kind = slides[-1].get("kind") or slides[-1].get("type")
        if first_kind != "cover":
            errors.append(f"[FIRST_NOT_COVER] {rel}")
        if last_kind != "summary":
            errors.append(f"[LAST_NOT_SUMMARY] {rel}")

        page_txt = page.read_text(encoding="utf-8")
        page_svgs = extract_page_svgs(page_txt)
        sol_nb = extract_solution_nb(page_txt)
        symbol_corpus = build_lesson_symbol_corpus(page_txt, sol_nb)
        deck_svgs: set[str] = set()
        has_todo_slide = False

        for s_idx, s in enumerate(slides, 1):
            kind = s.get("kind") or s.get("type")
            notes = s.get("speaker_notes", "")
            notes_str = "\n".join(notes) if isinstance(notes, list) else str(notes)
            if len(strip_md(notes_str)) < 50:
                errors.append(f"[SHORT_NOTES] {rel}#slide-{s_idx}: speaker_notes < 50 chars")

            src_anchor = s.get("source_anchor")
            if src_anchor is not None and str(src_anchor).strip():
                if not str(src_anchor).strip().startswith("#"):
                    errors.append(f"[INVALID_SOURCE_ANCHOR] {rel}#slide-{s_idx}: {src_anchor}")

            if kind == "visual" and s.get("image"):
                image_ref = s["image"]
                if not (WEB_DIR / image_ref).is_file():
                    errors.append(f"[MISSING_IMAGE_ASSET] {rel}#slide-{s_idx}: {image_ref}")
            elif kind == "visual":
                svg_ref = s.get("svg", "")
                svg_name = Path(svg_ref).name
                deck_svgs.add(svg_name)
                disk_svg = WEB_DIR / "assets" / "images" / svg_name
                if not svg_name or not disk_svg.exists():
                    errors.append(f"[MISSING_SVG_ASSET] {rel}#slide-{s_idx}: {svg_ref}")

            elif kind == "code":
                tabs = s.get("agent_tabs") or [s]
                for t in tabs:
                    code_text = (t.get("code") or "").rstrip("\n")
                    code_lines = code_text.splitlines()
                    if len(code_lines) > 22:
                        errors.append(f"[CODE_TOO_LONG] {rel}#slide-{s_idx}: {len(code_lines)} lines (>22)")
                    out_lines = (t.get("output") or "").rstrip("\n").splitlines()
                    if len(out_lines) > 14:
                        warnings.append(f"[OUTPUT_LONG] {rel}#slide-{s_idx}: {len(out_lines)} lines (>14)")
                    if symbol_corpus is not None:
                        syms = extract_code_symbols(code_text)
                        if syms:
                            total_code_symbols += len(syms)
                            hits = [sym for sym in syms if re.search(rf"\b{re.escape(sym)}\b", symbol_corpus)]
                            matched_code_symbols += len(hits)
                            if not hits:
                                errors.append(
                                    f"[SLIDE_CODE_SYMBOL_MISMATCH] {rel}#slide-{s_idx}: "
                                    f"def/class {syms} not found in {sol_nb} or linked lesson/apps"
                                )

            elif kind == "predict":
                choices = s.get("choices") or []
                if not isinstance(choices, list) or len(choices) < 2:
                    errors.append(f"[INVALID_PREDICT_CHOICES] {rel}#slide-{s_idx}: need >= 2 choices")
                ans_idx = s.get("answer_index")
                if not isinstance(ans_idx, int) or ans_idx < 0 or ans_idx >= len(choices):
                    errors.append(f"[INVALID_PREDICT_ANSWER] {rel}#slide-{s_idx}: answer_index={ans_idx}")
                if not strip_md(s.get("explanation", "")):
                    errors.append(f"[EMPTY_PREDICT_EXPLANATION] {rel}#slide-{s_idx}")
                p_code = (s.get("code") or "").rstrip("\n")
                if p_code and len(p_code.splitlines()) > 22:
                    errors.append(f"[CODE_TOO_LONG] {rel}#slide-{s_idx}: {len(p_code.splitlines())} lines (>22)")
                for c in choices:
                    if len(strip_md(c)) > 140:
                        warnings.append(f"[LONG_CHOICE] {rel}#slide-{s_idx}: {len(strip_md(c))} chars (>140)")

            elif kind == "checkpoint":
                if not s.get("done_items"):
                    errors.append(f"[EMPTY_CHECKPOINT_DONE] {rel}#slide-{s_idx}")
                if not s.get("next_items"):
                    errors.append(f"[EMPTY_CHECKPOINT_NEXT] {rel}#slide-{s_idx}")
                if not strip_md(s.get("key_question", "")):
                    errors.append(f"[EMPTY_CHECKPOINT_QUESTION] {rel}#slide-{s_idx}")

            elif kind in ("todo", "handoff"):
                has_todo_slide = True
                todos_val = s.get("todos") or s.get("steps")
                if not todos_val:
                    errors.append(f"[EMPTY_TODOS] {rel}#slide-{s_idx}")
                study_items = s.get("study_items")
                if study_items is not None:
                    if not isinstance(study_items, list) or any(not strip_md(it) for it in study_items):
                        errors.append(f"[INVALID_STUDY_ITEMS] {rel}#slide-{s_idx}")
                for t_item in list(todos_val or []) + list(study_items or []):
                    t_str = str(t_item)
                    if t_str.count("`") % 2 == 1:
                        errors.append(f"[UNCLOSED_BACKTICK_TODO] {rel}#slide-{s_idx}: {t_str[:80]}")
                    if "구현 구현" in t_str or ". 등 나머지" in t_str or "위 설명에 맞춰" in t_str:
                        errors.append(f"[ROBOTIC_TODO_TEXT] {rel}#slide-{s_idx}: {t_str[:80]}")
                    if t_str.rstrip().endswith(("…", "...")):
                        errors.append(f"[TRUNCATED_TODO_TEXT] {rel}#slide-{s_idx}: {t_str[:80]}")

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

    sym_pct = (matched_code_symbols / total_code_symbols * 100.0) if total_code_symbols else 100.0
    print(
        f"Validated {len(targets)} target decks ({total_slides} slides) | "
        f"code_symbols={matched_code_symbols}/{total_code_symbols} ({sym_pct:.1f}%) | "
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
