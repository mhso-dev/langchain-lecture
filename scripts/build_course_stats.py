#!/usr/bin/env python3
"""전 과정 실측 통계 매니페스트(docs/course-manifest.json) 생성 및 SSOT·링크·용어 검증기.

사용법:
    uv run python scripts/build_course_stats.py          # docs/course-manifest.json 생성/갱신
    uv run python scripts/build_course_stats.py --check  # 매니페스트·README·web/index.html·링크·고아 SVG 검증
    uv run python scripts/build_course_stats.py --json   # 실측 통계 JSON 출력
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
SPEC_DIR = ROOT / "docs" / "slides-spec"
MANIFEST_PATH = ROOT / "docs" / "course-manifest.json"
README_PATH = ROOT / "README.md"
INDEX_HTML_PATH = WEB_DIR / "index.html"
APPENDIX_B_PATH = WEB_DIR / "appendix-b" / "index.html"

TODO_RE = re.compile(r"#\s*TODO\b")
LINK_RE = re.compile(r"""(?:href|src)=["']([^"']+)["']""")
SVG_NAME_RE = re.compile(r"([A-Za-z0-9_.-]+\.svg)")
FRAGMENT_SUFFIXES = (".body.html", ".head.html", ".tail.html")


def compute_course_stats() -> dict[str, Any]:
    """저장소를 실시간 스캔해 전 과정 실측 통계를 계산합니다."""
    pre_pages = sorted((WEB_DIR / "pre-mid").rglob("*.html"))
    post_pages = sorted((WEB_DIR / "post-mid").rglob("*.html"))
    app_pages = sorted((WEB_DIR / "appendix").rglob("*.html"))
    app_c_pages = sorted((WEB_DIR / "appendix-c").glob("*.html"))
    app_d_pages = sorted((WEB_DIR / "appendix-d").glob("*.html"))
    app_b_pages = sorted((WEB_DIR / "appendix-b").rglob("*.html"))
    has_index = (WEB_DIR / "index.html").exists()
    has_concept_map = (WEB_DIR / "concept-map.html").exists()

    main_web_pages = (
        int(has_index)
        + int(has_concept_map)
        + len(pre_pages)
        + len(post_pages)
        + len(app_pages)
        + len(app_c_pages)
        + len(app_d_pages)
    )

    spec_files = sorted(SPEC_DIR.rglob("*.json"))
    total_slides = 0
    for sp in spec_files:
        data = json.loads(sp.read_text(encoding="utf-8"))
        total_slides += len(data.get("slides", []))

    sol_main = sorted((ROOT / "notebooks").glob("unit-*/*.ipynb"))
    stu_main = sorted((ROOT / "notebooks-student").glob("unit-*/*.ipynb"))
    sol_app = sorted((ROOT / "appendix" / "notebooks").glob("*.ipynb"))
    stu_app = sorted((ROOT / "appendix" / "notebooks-student").glob("*.ipynb"))

    sol_c = sorted((ROOT / "notebooks" / "appendix-c").glob("*.ipynb"))
    stu_c = sorted((ROOT / "notebooks-student" / "appendix-c").glob("*.ipynb"))
    solution_notebooks = len(sol_main) + len(sol_app) + len(sol_c)
    student_notebooks = len(stu_main) + len(stu_app) + len(stu_c)
    total_notebooks = solution_notebooks + student_notebooks

    mini_projects = len(sorted((ROOT / "notebooks").glob("unit-*/mp*.ipynb")))
    svg_files = sorted((WEB_DIR / "assets" / "images").glob("*.svg"))

    student_code_todos = 0
    student_todo_cells = 0
    for nb_path in [*stu_main, *stu_app, *stu_c]:
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        for cell in nb.get("cells", []):
            if cell.get("cell_type") != "code":
                continue
            src = "".join(cell.get("source", []))
            hits = len(TODO_RE.findall(src))
            if hits:
                student_code_todos += hits
                student_todo_cells += 1

    return {
        "schema_version": 1,
        "course_hours": {
            "pre_mid_regular": 336,
            "post_mid_regular": 264,
            "total_regular": 600,
            "total_curriculum": 960,
        },
        "web_pages": {
            "portal_home": int(has_index),
            "concept_map": int(has_concept_map),
            "pre_mid": len(pre_pages),
            "post_mid": len(post_pages),
            "appendix": len(app_pages),
            "main_textbook_total": main_web_pages,
            "appendix_b": len(app_b_pages),
            "appendix_c": len(app_c_pages),
            "appendix_d": len(app_d_pages),
            "total_main_html_incl_appendix_b": main_web_pages + len(app_b_pages),
        },
        "slides": {
            "deck_count": len(spec_files),
            "total_slides": total_slides,
        },
        "notebooks": {
            "solution_main": len(sol_main),
            "solution_appendix_c": len(sol_c),
            "student_appendix_c": len(stu_c),
            "solution_appendix": len(sol_app),
            "solution_total": solution_notebooks,
            "student_main": len(stu_main),
            "student_appendix": len(stu_app),
            "student_total": student_notebooks,
            "total": total_notebooks,
            "student_code_todos": student_code_todos,
            "student_todo_cells": student_todo_cells,
        },
        "mini_projects": {
            "count": mini_projects,
        },
        "assets": {
            "svg_diagrams": len(svg_files),
        },
    }


def audit_links_and_svgs() -> dict[str, Any]:
    """다운로드 자료와 별책 조각을 제외한 웹 페이지의 내부 링크와 고아 SVG를 검사합니다."""
    disk_svgs = {p.name for p in (WEB_DIR / "assets" / "images").glob("*.svg")}
    referenced_svgs: set[str] = set()
    broken_links: list[dict[str, str]] = []
    checked_html_count = 0

    for html_path in sorted(WEB_DIR.rglob("*.html")):
        rel_web = html_path.relative_to(WEB_DIR).as_posix()
        if rel_web.startswith("assets/downloads/"):
            continue
        if rel_web.startswith("practice-book/") and rel_web.endswith(FRAGMENT_SUFFIXES):
            continue
        checked_html_count += 1
        text = html_path.read_text(encoding="utf-8", errors="ignore")
        is_pb_app_static = rel_web.startswith("practice-book/") and "/static/" in rel_web

        for m in LINK_RE.finditer(text):
            url = m.group(1).strip()
            clean = url.split("#", 1)[0].split("?", 1)[0].strip()
            if clean.endswith(".svg"):
                referenced_svgs.add(Path(clean).name)
            if url.startswith(("http://", "https://", "mailto:", "tel:", "#", "javascript:", "data:")):
                continue
            if "{{" in url or "${" in url or not clean:
                continue
            # 별책 FastAPI 예제 앱(starter/solution .../static/console.html)의 서버 루트 경로(/static/...)는 런타임 마운트 경로
            if is_pb_app_static and clean.startswith("/"):
                continue
            target = (WEB_DIR / clean.lstrip("/")).resolve() if clean.startswith("/") else (html_path.parent / clean).resolve()
            if not target.exists():
                broken_links.append({"page": f"web/{rel_web}", "href_or_src": url})

    # JS / CSS 내 SVG 참조도 포함
    for asset in sorted((WEB_DIR / "assets").rglob("*")):
        if asset.suffix in (".js", ".css"):
            txt = asset.read_text(encoding="utf-8", errors="ignore")
            for m in SVG_NAME_RE.finditer(txt):
                referenced_svgs.add(m.group(1))

    # notebooks / notebooks-challenge 내 SVG 참조(심화 도전 노트북 전용 도식)도 포함
    for nb_dir in (ROOT / "notebooks", ROOT / "notebooks-challenge"):
        if nb_dir.exists():
            for nb_file in sorted(nb_dir.rglob("*.ipynb")):
                txt = nb_file.read_text(encoding="utf-8", errors="ignore")
                for m in SVG_NAME_RE.finditer(txt):
                    referenced_svgs.add(m.group(1))

    orphan_svgs = sorted(disk_svgs - referenced_svgs)
    return {
        "checked_html_files": checked_html_count,
        "broken_links": broken_links,
        "disk_svg_count": len(disk_svgs),
        "referenced_svg_count": len(disk_svgs & referenced_svgs),
        "orphan_svgs": orphan_svgs,
    }


def check_ssot_documents(stats: dict[str, Any]) -> list[str]:
    """docs/course-manifest.json, README.md, web/index.html, web/appendix-b/index.html 핵심 수치·링크·용어 정합성 검증."""
    errors: list[str] = []

    # 1) docs/course-manifest.json 일치 여부
    if not MANIFEST_PATH.exists():
        errors.append(f"[MISSING_MANIFEST] {MANIFEST_PATH.relative_to(ROOT)} 파일이 없습니다.")
    else:
        try:
            saved = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"[INVALID_MANIFEST_JSON] {exc}")
            saved = None
        if saved is not None and saved != stats:
            errors.append(
                "[MANIFEST_DRIFT] docs/course-manifest.json이 현재 저장소 실측치와 다릅니다. "
                "`uv run python scripts/build_course_stats.py`로 갱신하세요."
            )

    pages_n = stats["web_pages"]["main_textbook_total"]
    decks_n = stats["slides"]["deck_count"]
    slides_n = stats["slides"]["total_slides"]
    sol_n = stats["notebooks"]["solution_total"]
    stu_n = stats["notebooks"]["student_total"]
    nb_total = stats["notebooks"]["total"]
    todos_n = stats["notebooks"]["student_code_todos"]
    mp_n = stats["mini_projects"]["count"]
    svg_n = stats["assets"]["svg_diagrams"]

    slides_fmt = f"{slides_n:,}"
    todos_fmt = f"{todos_n:,}"

    # 2) README.md 핵심 수치 · 안내 정합성
    readme_txt = README_PATH.read_text(encoding="utf-8")
    readme_required = [
        (f"{pages_n}페이지", f"README.md에 메인 웹 교재 실측 페이지 수({pages_n}페이지)가 없습니다."),
        (f"{decks_n}개 덱 · {slides_fmt}장", f"README.md에 슬라이드 실측치({decks_n}개 덱 · {slides_fmt}장)가 없습니다."),
        (f"총 {nb_total}개", f"README.md에 노트북 총합(총 {nb_total}개)이 없습니다."),
        (f"완성본 {sol_n}", f"README.md에 완성본 노트북 수(완성본 {sol_n})가 없습니다."),
        (f"{todos_fmt}개", f"README.md에 학생용 코드 #TODO 실측치({todos_fmt}개)가 없습니다."),
        (f"{svg_n}종", f"README.md에 SVG 다이어그램 실측치({svg_n}종)가 없습니다."),
        ("concept-map.html", "README.md에 전 과정 개념 지도(concept-map.html) 안내가 없습니다."),
        ("scripts/doctor.py", "README.md에 자가진단기(scripts/doctor.py) 안내가 없습니다."),
    ]
    for needle, msg in readme_required:
        if needle not in readme_txt:
            errors.append(f"[README_SSOT_MISMATCH] {msg}")
    if re.search(r"SVG\s*다이어그램\s*(?<!\d)26종|(?<!\d)26종의\s*한국어\s*SVG", readme_txt):
        errors.append("[README_STALE_TERM] README.md에 낡은 'SVG 26종' 표기가 남아 있습니다.")

    # 3) web/index.html 핵심 수치 · 링크 정합성
    index_txt = INDEX_HTML_PATH.read_text(encoding="utf-8")
    index_required = [
        (f"{pages_n}페이지", f"web/index.html에 메인 웹 교재 실측 페이지 수({pages_n}페이지)가 없습니다."),
        (f"{decks_n}개 덱 · {slides_fmt}장", f"web/index.html에 슬라이드 실측치({decks_n}개 덱 · {slides_fmt}장)가 없습니다."),
        (f"{nb_total}개", f"web/index.html에 노트북 총합({nb_total}개)이 없습니다."),
        (f"{mp_n}종", f"web/index.html에 미니 프로젝트 수({mp_n}종)가 없습니다."),
        (f"{svg_n}종", f"web/index.html에 SVG 다이어그램 실측치({svg_n}종)가 없습니다."),
        ("./concept-map.html", "web/index.html에 ./concept-map.html 바로가기 링크가 없습니다."),
    ]
    for needle, msg in index_required:
        if needle not in index_txt:
            errors.append(f"[INDEX_SSOT_MISMATCH] {msg}")
    if f"완성본 {sol_n}" not in index_txt or f"{stu_n}" not in index_txt:
        errors.append(f"[INDEX_SSOT_MISMATCH] web/index.html에 완성본 {sol_n} / 학생용 {stu_n} 수치가 없습니다.")

    # 4) web/appendix-b/index.html 부록 범위 정합성
    if APPENDIX_B_PATH.exists():
        app_b_txt = APPENDIX_B_PATH.read_text(encoding="utf-8")
        if "A-01~12" in app_b_txt:
            errors.append("[APPENDIX_B_STALE_RANGE] web/appendix-b/index.html에 낡은 'A-01~12' 표기가 남아 있습니다.")
        if "A-01~14" not in app_b_txt:
            errors.append("[APPENDIX_B_MISSING_RANGE] web/appendix-b/index.html에 'A-01~14' 표기가 없습니다.")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="전 과정 실측 통계 매니페스트 생성 및 SSOT·링크 검증기")
    parser.add_argument("--check", action="store_true", help="매니페스트·문서 수치·내부 링크·고아 SVG 검증 (불일치 시 Exit 1)")
    parser.add_argument("--json", action="store_true", help="실측 통계를 JSON으로 출력")
    args = parser.parse_args(argv)

    stats = compute_course_stats()

    if args.check:
        ssot_errors = check_ssot_documents(stats)
        link_audit = audit_links_and_svgs()
        all_errors = list(ssot_errors)
        for bl in link_audit["broken_links"]:
            all_errors.append(f"[BROKEN_LINK] {bl['page']} -> {bl['href_or_src']}")
        for orphan in link_audit["orphan_svgs"]:
            all_errors.append(f"[ORPHAN_SVG] web/assets/images/{orphan}")

        if args.json:
            print(
                json.dumps(
                    {"stats": stats, "link_audit": link_audit, "errors": all_errors},
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            wp = stats["web_pages"]
            sl = stats["slides"]
            nb = stats["notebooks"]
            print("=== 전 과정 통계 SSOT · 내부 링크 · 고아 SVG 검증 결과 ===")
            print(
                f"  - 웹 교재 페이지 : {wp['main_textbook_total']}p "
                f"(홈 {wp['portal_home']} + 개념지도 {wp['concept_map']} + 전반부 {wp['pre_mid']} + 후반부 {wp['post_mid']} + 부록 A {wp['appendix']} + 부록 C {wp['appendix_c']} + 부록 D {wp['appendix_d']} | 부록B {wp['appendix_b']})"
            )
            print(f"  - 강의 슬라이드  : {sl['deck_count']}개 덱 · {sl['total_slides']:,}장")
            print(
                f"  - 노트북 · TODO  : 완성본 {nb['solution_total']} + 학생용 {nb['student_total']} = {nb['total']}개 | "
                f"학생용 코드 #TODO {nb['student_code_todos']:,}개 ({nb['student_todo_cells']}셀)"
            )
            print(f"  - 미니PJT · SVG  : 미니PJT {stats['mini_projects']['count']}종 | SVG {stats['assets']['svg_diagrams']}종")
            print(
                f"  - 링크 · 고아SVG : HTML {link_audit['checked_html_files']}편 점검 (깨진 링크 {len(link_audit['broken_links'])}건) | "
                f"SVG 참조 {link_audit['referenced_svg_count']}/{link_audit['disk_svg_count']} (고아 {len(link_audit['orphan_svgs'])}건)"
            )
            if all_errors:
                print(f"\n❌ 검증 실패 ({len(all_errors)}건):")
                for err in all_errors[:40]:
                    print(f"  - {err}")
            else:
                print("\n✅ 매니페스트 SSOT · README/포털 수치 · 전체 내부 링크 · 고아 SVG 0건 검증을 통과했습니다.")
        return 1 if all_errors else 0

    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(stats, ensure_ascii=False, indent=2))
    else:
        print(f"✅ {MANIFEST_PATH.relative_to(ROOT)} 생성/갱신 완료")
        print(
            f"   웹 {stats['web_pages']['main_textbook_total']}p | "
            f"슬라이드 {stats['slides']['deck_count']}덱 · {stats['slides']['total_slides']:,}장 | "
            f"노트북 {stats['notebooks']['total']}개 (TODO {stats['notebooks']['student_code_todos']:,}개) | "
            f"MP {stats['mini_projects']['count']}종 | SVG {stats['assets']['svg_diagrams']}종"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
