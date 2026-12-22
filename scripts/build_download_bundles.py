"""웹 교재에서 내려받는 실습 소스와 독립 실습 별책 번들을 생성합니다."""

from __future__ import annotations

import os
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "web" / "assets" / "downloads"

EXCLUDED_DIR_NAMES = {
    ".git",
    ".github",
    ".venv",
    ".vercel",
    ".orca",
    ".agents",
    ".claude",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".ipynb_checkpoints",
    "node_modules",
    "dist",
    ".vite",
    "reference",
    "runtime",
}

EXCLUDED_FILE_NAMES = {
    ".runtime.json",
    ".DS_Store",
    ".env",
    ".env.local",
    ".env.production",
    ".env.development",
}

SECRET_PATTERNS = [
    re.compile(r"sk-proj-[A-Za-z0-9_-]{35,}"),
    re.compile(r"lsv2_(?:pt|sk)_[A-Za-z0-9_-]{25,}"),
]


def should_skip(rel_path: Path) -> bool:
    parts = rel_path.parts
    excluded = EXCLUDED_DIR_NAMES
    if parts[:3] == ("web", "practice-book", "post"):
        # These folders contain the workflow and hook templates students edit.
        excluded = excluded - {".github", ".claude"}
    elif parts[:2] == (".github", "workflows"):
        # Unit 10-08 and Unit 11-06 inspect the live GitHub Actions workflow.
        excluded = excluded - {".github"}
    elif parts[:2] == ("apps", "daypilot"):
        # Unit 12 DayPilot hands-on labs and tests read .agents/ and .claude/ harness configs.
        excluded = excluded - {".agents", ".claude"}
    if any(part in excluded for part in parts):
        return True
    if any(part.startswith("chroma_") for part in parts):
        return True
    name = rel_path.name
    if name in EXCLUDED_FILE_NAMES:
        return True
    if name.startswith(".env") and name != ".env.example":
        return True
    if name.endswith((".pyc", ".pyo", ".db-shm", ".db-wal")):
        return True
    return False


def iter_clean_files(target: Path) -> list[Path]:
    if not target.exists():
        return []
    if target.is_file():
        rel = target.relative_to(ROOT)
        return [] if should_skip(rel) else [target]
    collected: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(target):
        dp = Path(dirpath)
        rel_dir = dp.relative_to(ROOT)
        dirnames[:] = sorted(
            d for d in dirnames if not should_skip(rel_dir / d)
        )
        for fn in sorted(filenames):
            fp = dp / fn
            if not should_skip(fp.relative_to(ROOT)):
                collected.append(fp)
    return collected


def check_no_secrets(fp: Path) -> None:
    if fp.suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".woff", ".woff2", ".sqlite3", ".db"}:
        return
    try:
        text = fp.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return
    for rx in SECRET_PATTERNS:
        m = rx.search(text)
        if m and "replace-with-your" not in m.group(0):
            raise RuntimeError(f"Secret-like token detected in {fp.relative_to(ROOT)}!")


def build_zip(zip_name: str, archive_root: str, targets: list[str]) -> tuple[Path, int, float]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / zip_name
    seen: set[Path] = set()
    files: list[Path] = []
    for rel_str in targets:
        for fp in iter_clean_files(ROOT / rel_str):
            rel = fp.relative_to(ROOT)
            if rel not in seen:
                seen.add(rel)
                files.append(fp)

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fp in sorted(files, key=lambda p: p.relative_to(ROOT).as_posix()):
            check_no_secrets(fp)
            rel = fp.relative_to(ROOT).as_posix()
            zf.write(fp, arcname=f"{archive_root}/{rel}")

    mb = out_path.stat().st_size / (1024 * 1024)
    return out_path, len(files), mb


def main() -> None:
    common_root_files = [
        "README.md",
        "web/roadmap.html",
        "web/roadmap.pdf",
        "pyproject.toml",
        "uv.lock",
        ".python-version",
        ".env.example",
        ".dockerignore",
    ]
    pre_mid_units = [f"unit-0{i}" for i in range(1, 7)]
    # Git 실습은 압축을 푼 뒤 브라우저와 터미널만으로 따라갈 수 있게 한다.
    git_lessons = [
        "web/pre-mid/unit-01/12-git-basics-branch.html",
        "web/pre-mid/unit-01/13-github-pr-conflict-repro.html",
        "web/slides/pre-mid/unit-01/12-git-basics-branch.html",
        "web/slides/pre-mid/unit-01/13-github-pr-conflict-repro.html",
        "web/assets/css/style.css",
        "web/assets/css/slides.css",
        "web/assets/js/app.js",
        "web/assets/js/slides.js",
        "web/assets/js/syntax-hl.js",
        "web/assets/js/micro-labs.js",
    ]
    post_mid_nb_units = ["unit-07", "unit-08", "unit-09", "unit-10", "unit-10b", "unit-11", "unit-12"]
    post_mid_app_units = ["unit-07", "unit-09", "unit-10b", "unit-11", "daypilot"]

    bundles = [
        (
            "practice-book.zip",
            "langchain-practice",
            ["web/practice-book", "web/appendix-b", "web/assets/css", "web/assets/js"],
        ),
        (
            "langchain-lecture-full.zip",
            "langchain-lecture",
            [
                *common_root_files,
                *git_lessons,
                ".github/workflows/care-agent-ci.yml",
                "docs/curriculum.md",
                "docs/post-mid-reorganization.md",
                "docs/course-manifest.json",
                "src",
                "notebooks",
                "notebooks-student",
                "apps",
                "apps-student",
                "data",
                "deploy",
                "scripts",
                "tests",
                "appendix",
                "web/assets/images",
            ],
        ),
        (
            "langchain-lecture-pre-mid.zip",
            "langchain-lecture-pre-mid",
            [
                *common_root_files,
                *git_lessons,
                "src",
                "scripts/doctor.py",
                "data/docs",
                "data/eval",
                "web/assets/images",
                "notebooks/appendix-c",
                "notebooks-student/appendix-c",
                *[f"notebooks/{u}" for u in pre_mid_units],
                *[f"notebooks-student/{u}" for u in pre_mid_units],
                *[f"apps/{u}" for u in pre_mid_units if (ROOT / "apps" / u).exists()],
                "apps/mini-projects/mp03_interview_coach_app.py",
                "apps/mini-projects/mp05_hr_hybrid_rag_app.py",
                "apps-student/mini-projects/mp03_interview_coach_starter.py",
                "apps-student/mini-projects/mp05_hr_hybrid_rag_starter.py",
            ],
        ),
        (
            "langchain-lecture-post-mid.zip",
            "langchain-lecture-post-mid",
            [
                *common_root_files,
                ".github/workflows/care-agent-ci.yml",
                "docs/curriculum.md",
                "docs/post-mid-reorganization.md",
                "docs/course-manifest.json",
                "src",
                "data",
                "deploy",
                "scripts",
                "tests",
                "web/assets/images",
                *[f"notebooks/{u}" for u in post_mid_nb_units],
                *[f"notebooks-student/{u}" for u in post_mid_nb_units],
                *[f"apps/{u}" for u in post_mid_app_units if (ROOT / "apps" / u).exists()],
                "apps/mini-projects/mp12_hitl_guardrail_desk_app.py",
                "apps/mini-projects/mp13_sales_sse_api.py",
                "apps/mini-projects/mp13_sales_hitl_console_app.py",
                "apps-student/mini-projects/mp12_hitl_guardrail_desk_starter.py",
                "apps-student/mini-projects/mp13_sales_sse_api_starter.py",
            ],
        ),
        (
            "langchain-lecture-appendix.zip",
            "langchain-lecture-appendix",
            [
                ".env.example",
                "appendix",
                "web/assets/images",
            ],
        ),
    ]

    for zip_name, arc_root, targets in bundles:
        out_path, count, mb = build_zip(zip_name, arc_root, targets)
        print(f"Built {out_path.relative_to(ROOT)}: {count} files ({mb:.2f} MB)")


if __name__ == "__main__":
    main()
