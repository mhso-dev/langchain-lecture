"""Publish deterministic project-relative downloads. Never execute lesson code."""

from __future__ import annotations

import ast
import json
import os
import re
import shutil
import tempfile
import zipfile
from functools import cache
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
OUT_DIR = WEB / "assets/downloads"
OLD_BUNDLES = (
    "langchain-lecture-full.zip",
    "langchain-lecture-pre-mid.zip",
    "langchain-lecture-post-mid.zip",
    "langchain-lecture-appendix.zip",
    "practice-book.zip",
)
STUDENT_PROJECT = "langchain-lecture.zip"
CORE = "course-core-helpers.zip"
APPENDIX = "appendix-core-helpers.zip"
DAYPILOT = "daypilot-project.zip"
INSTRUCTOR_OUT = ROOT / "dist" / "langchain-lecture-instructor-notebooks.zip"

STUDENT_README = """# 2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정 — 학생용 실습 프로젝트

## 빠른 시작 (압축 해제 후 1회 실행)

1. `uv`가 설치된 상태에서 이 폴더(`langchain-lecture/`)에서 터미널을 열고 아래 명령 한 줄만 실행하면 **Python 3.12와 전 과정 의존성 라이브러리 49종이 자동으로 설치**됩니다.

```bash
uv sync
```

2. 설치가 끝나면 JupyterLab을 실행해 `notebooks-student/` 아래의 단원별 실습 노트북을 엽니다.

```bash
uv run jupyter lab
```

3. 1~7일차(`Unit 01`)는 API 키 없이 바로 실습하며, 8일차(`Unit 02-03강`)부터는 이 폴더의 `.env` 파일을 열어 본인 `OPENAI_API_KEY`를 입력하고 저장하세요.
"""


def is_solution_notebook(path: str) -> bool:
    """강사용 완성본 해설 노트북(.ipynb)은 공개 웹 다운로드에서 제외하고 별도 강사용 번들로만 패키징합니다."""
    return path.endswith(".ipynb") and path.startswith(("notebooks/", "appendix/notebooks/"))
PACKAGES = {
    "langchain_lecture": "src/langchain_lecture",
    "appendix_lab": "appendix/src/appendix_lab",
}
BRIDGE = "notebooks/unit-07/00_python_bridge.ipynb"
SPECIAL_NOTEBOOKS = {
    "pre-mid/unit-01/12-git-basics-branch.html": "notebooks/unit-01/12_git_basics_branch.ipynb",
    "pre-mid/unit-01/13-github-pr-conflict-repro.html": "notebooks/unit-01/13_github_pr_conflict_repro.ipynb",
    "post-mid/unit-07/index.html": BRIDGE,
    "post-mid/unit-11/index.html": BRIDGE,
}
# These stand-alone apps need not appear in the notebook's imports or commands.
STREAMLIT_APPS = {
    "pre-mid/unit-02/10-streamlit-basics-text-display.html": "apps/unit-02/01_streamlit_text_and_data.py",
    "pre-mid/unit-02/11-streamlit-widgets-and-layout.html": "apps/unit-02/02_streamlit_widgets_layout.py",
    "pre-mid/unit-02/12-streamlit-rerun-and-session-state.html": "apps/unit-02/02b_streamlit_rerun_state.py",
    "pre-mid/unit-02/13-streamlit-first-chatbot.html": "apps/unit-02/03_first_chatbot.py",
}
OPTIONAL_APPS = {
    "post-mid/unit-09/01b-typesafe-jev-basics-and-langchain-decisions.html": "apps/unit-07/03_jev_decision_playground.py",
    "post-mid/unit-09/01c-typesafe-jev-langgraph-and-agent-middleware.html": "apps/unit-07/03_jev_decision_playground.py",
    "post-mid/unit-10/01-deep-agents-virtual-fs-and-composite-backend.html": "apps/unit-10b/01_deep_agent_streamlit_studio.py",
    "post-mid/unit-10/02-coding-and-analysis-harness-skills-subagents.html": "apps/unit-10b/01_deep_agent_streamlit_studio.py",
    "post-mid/unit-13/03-fastapi-async-lifespan-and-pydantic-contracts.html": "apps/unit-09/care_agent_api_lite.py",
    "post-mid/unit-13/04-sse-streaming-and-hitl-resume-endpoints.html": "apps/unit-09/care_agent_api_lite.py",
}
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
SECRET_PATTERNS = [
    re.compile(r"sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{35,}"),
    re.compile(r"lsv2_(?:pt|sk)_[A-Za-z0-9_-]{25,}"),
    re.compile(r"(?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{35,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


def should_skip(rel_path: Path) -> bool:
    parts = rel_path.parts
    excluded = EXCLUDED_DIR_NAMES
    if parts[:2] == (".github", "workflows"):
        excluded = excluded - {".github"}
    elif parts[:2] == ("apps", "daypilot"):
        excluded = excluded - {".agents", ".claude"}
    if any(
        part in excluded or part.lstrip(".").startswith(("chroma_", "faiss_"))
        for part in parts
    ):
        return True
    name = rel_path.name
    return (
        name in {".runtime.json", ".DS_Store", "credentials.json", "secrets.toml"}
        or (name.startswith(".env") and name != ".env.example")
        or name.endswith(
            (".pyc", ".pyo", ".db-shm", ".db-wal", ".db", ".sqlite3", ".pem", ".key")
        )
    )


def check_no_secrets(fp: Path) -> bytes:
    """Return exactly the bytes that passed the publication scan."""
    content = fp.read_bytes()
    text = content.decode("utf-8", errors="ignore")
    for rx in SECRET_PATTERNS:
        if any("replace-with-your" not in m[0] for m in rx.finditer(text)):
            raise RuntimeError(f"Secret-like token detected in {fp.relative_to(ROOT)}!")
    return content


def collect(*patterns: str) -> set[str]:
    """Only allow explicitly selected project trees, pruning caches before descent."""
    files = set()
    for pattern in patterns:
        matches = list(ROOT.glob(pattern))
        if not matches:
            raise FileNotFoundError(pattern)
        for target in matches:
            rel = target.relative_to(ROOT)
            if should_skip(rel) or target.resolve() != target:
                continue
            if target.is_file():
                files.add(rel.as_posix())
                continue
            for parent, dirs, names in os.walk(target):
                folder = Path(parent).relative_to(ROOT)
                dirs[:] = [d for d in dirs if not should_skip(folder / d)]
                for name in names:
                    file = folder / name
                    if not should_skip(file) and not (ROOT / file).is_symlink():
                        files.add(file.as_posix())
    return files


def inventory() -> tuple[set[str], dict[str, set[str]]]:
    core = collect(
        "pyproject.toml",
        "uv.lock",
        ".python-version",
        ".env.example",
        ".gitignore",
        ".dockerignore",
        "scripts/doctor.py",
        "src/langchain_lecture/*.py",
    )
    appendix = collect(
        "appendix/pyproject.toml",
        "appendix/uv.lock",
        "appendix/.python-version",
        "appendix/README.md",
        "appendix/alembic.ini",
        "appendix/alembic",
        "appendix/src/appendix_lab/*.py",
        "appendix/assets/images/*.svg",
    )
    files = (
        core
        | appendix
        | collect(
            ".github/workflows/care-agent-ci.yml",
            "deploy/unit-10",
            "notebooks/unit-*/*.ipynb",
            "notebooks-student/unit-*/*.ipynb",
            "notebooks/appendix-c/*.ipynb",
            "notebooks-student/appendix-c/*.ipynb",
            "notebooks-challenge/unit-*/*.ipynb",
            "appendix/notebooks/*.ipynb",
            "appendix/notebooks-student/*.ipynb",
            "apps/unit-*",
            "apps/mini-projects/*.py",
            "apps-student/mini-projects/*.py",
            "appendix/apps/*.py",
            "data/docs",
            "data/eval",
            "data/mp04_samples",
            "data/skills",
            "data/unit-07",
            "data/unit-08",
            "data/unit-11",
            # These are opened directly by the Streamlit and CI lessons.
            "notebooks/unit-*/streamlit-example/*.py",
            "appendix/notebooks/streamlit-example/*.py",
            "scripts/run_deploy_gate.py",
            "tests/test_care_service_smoke.py",
            "tests/test_model_api.py",
            "tests/test_unit05_hitl_app.py",
        )
    )
    return files, {CORE: core, APPENDIX: appendix, DAYPILOT: collect("apps/daypilot")}


def lesson_pages() -> list[str]:
    patterns = (
        "pre-mid/**/*.html",
        "post-mid/**/*.html",
        "appendix/*.html",
        "appendix-c/*.html",
    )
    return sorted(
        p.relative_to(WEB).as_posix()
        for pattern in patterns
        for p in WEB.glob(pattern)
        if p.name != "reading-guide.html"
    )


@cache
def reading_guide_rows() -> dict[str, str]:
    """Index each guide row by its lesson link, keeping file references local to that row."""
    rows = {}
    for phase in ("pre-mid", "post-mid"):
        guide = WEB / phase / "reading-guide.html"
        soup = BeautifulSoup(guide.read_text(encoding="utf-8"), "html.parser")
        for row in soup.select("tr"):
            links = [a["href"] for a in row.select("a[href]")]
            text = "\n".join([row.get_text(" ", strip=True), *links])
            for href in links:
                url = urlsplit(urljoin(f"/{phase}/", href))
                if url.scheme or url.netloc or not url.path.endswith(".html"):
                    continue
                page = url.path.lstrip("/")
                rows[page] = rows.get(page, "") + "\n" + text
    return rows


def notebooks(page: str, soup: BeautifulSoup, files: set[str]) -> list[str]:
    complete = [SPECIAL_NOTEBOOKS[page]] if page in SPECIAL_NOTEBOOKS else []
    for badge in soup.select(".badge-nb"):
        complete.extend(
            re.findall(r"(?:appendix/)?notebooks/[\w./-]+\.ipynb", badge.get_text())
        )
    result = []
    for path in dict.fromkeys(complete):
        if path not in files:
            raise FileNotFoundError(f"{page}: {path}")
        for folder in ("notebooks-student", "notebooks", "notebooks-challenge"):
            sibling = path.replace("notebooks/", folder + "/", 1)
            if sibling in files and not is_solution_notebook(sibling):
                result.append(sibling)
    return result


@cache
def python_source(path: str) -> tuple[str, ast.Module]:
    raw = (ROOT / path).read_text(encoding="utf-8")
    if path.endswith(".ipynb"):
        cells = []
        for cell in json.loads(raw)["cells"]:
            if cell["cell_type"] != "code":
                continue
            code = "".join(cell["source"])
            if code.startswith("%%writefile "):
                header, _, code = code.partition("\n")
                if not header.endswith(".py"):
                    continue
            cells.append(code)
        raw = "\n\n".join(cells)
    return raw, ast.parse(raw, filename=path)


@cache
def assignment(path: str, name: str):
    """Read the actual loader defaults and lazy exports without importing the course."""
    for node in python_source(path)[1].body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            target = node.target if isinstance(node, ast.AnnAssign) else node.targets[0]
            if isinstance(target, ast.Name) and target.id == name:
                return ast.literal_eval(node.value)
    raise ValueError(f"{path}: missing {name}")


def imports(path: str, tree: ast.Module, files: set[str]) -> set[str]:
    helpers = set()
    lazy = {"nb_helpers": "_LAZY_NB_HELPERS", "jev_lab": "_LAZY_JEV_LAB"}
    for stmt in tree.body:
        # __getattr__ imports one of two modules only when the exported name is requested.
        if (
            path.endswith("/__init__.py")
            and isinstance(stmt, ast.FunctionDef)
            and stmt.name == "__getattr__"
        ):
            continue
        for node in ast.walk(stmt):
            if isinstance(node, ast.Import):
                names = [item.name for item in node.names]
            elif isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    base = (Path(path).parent.name + "." + base).rstrip(".")
                names = [f"{base}.{item.name}" for item in node.names]
            else:
                continue
            for name in names:
                package, _, sub = name.partition(".")
                if package not in PACKAGES:
                    continue
                folder = PACKAGES[package]
                init = f"{folder}/__init__.py"
                helpers.add(init)
                mod = f"{folder}/{sub.split('.')[0]}.py"
                if mod in files:
                    helpers.add(mod)
                elif package == "langchain_lecture":
                    for module, export in lazy.items():
                        if sub == "*" or sub in assignment(init, export):
                            helpers.add(f"{folder}/{module}.py")
    return helpers


def app_calls(tree: ast.Module) -> set[str]:
    result = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
        if (
            name in {"start_http_mcp_server", "astart_http_mcp_server"}
            and not node.args
        ):
            result.add("apps/unit-07/mcp_care_server.py")
        if (
            name != "load_course_app"
            or not node.args
            or not isinstance(node.args[0], ast.Constant)
        ):
            continue
        unit = node.args[0].value
        filename = next(
            (kw.value for kw in node.keywords if kw.arg == "filename"), None
        )
        if len(node.args) > 1:
            filename = node.args[1]
        if isinstance(filename, ast.Constant) and filename.value:
            app = Path(filename.value).with_suffix(".py").as_posix()
        else:
            app = assignment(
                "src/langchain_lecture/nb_helpers.py", "_DEFAULT_APP_FILES"
            )[unit]
        result.add(f"apps/{unit}/{app}")
    return result


def path_text(text: str) -> str:
    # ROOT / "apps" / "unit-09" / "model_api.py" and literal paths share one matcher.
    return re.sub(r"""["']\s*/\s*["']""", "/", text)


def resources(text: str, files: set[str], *, bare_names: bool = True) -> set[str]:
    text = path_text(text)
    result = set()
    tokens = set(re.findall(r"[a-zA-Z0-9_.-]+\.(?:py|html|json)", text))
    for path in files:
        if (
            path.startswith(
                ("apps/", "apps-student/", "appendix/apps/", "tests/", "scripts/")
            )
            or "/streamlit-example/" in path
        ):
            filename = Path(path).name
            if path in text or (
                bare_names and filename != "index.html" and filename in tokens
            ):
                result.add(path)
        elif (
            path.startswith((".github/", "data/"))
            and bare_names
            and path in text
            # Extension boundaries matter for .hwp and .hwpx.
            and re.search(re.escape(path) + r"(?![a-zA-Z0-9_-])", text)
        ):
            result.add(path)
    if "static/index.html" in text:
        result.add("apps/unit-09/static/index.html")
    if "deploy/unit-10" in text and bare_names:
        result.update(p for p in files if p.startswith("deploy/unit-10/"))
        if "compose.model.yml" in text:
            result.add("apps/unit-09/model_api.py")
        if "docker compose up" in text or "care_agent_api:app" in text:
            result.add("apps/unit-09/care_agent_api.py")
    if ".dockerignore" in text:
        result.add(".dockerignore")
    if 'ROOT / ".env.example"' in text:
        result.add(".env.example")
    return result


def datasets(tree: ast.Module, files: set[str], used: set[str]) -> set[str]:
    # Fixture names in docstrings, synthetic citations and optional self-tests are not reads.
    literals = set()
    folders = set()
    for stmt in tree.body:
        if (
            isinstance(stmt, ast.FunctionDef)
            and stmt.name in {"run_evaluator_unit_tests", "load_dev_eval_items"}
            and stmt.name not in used
        ):
            continue
        for node in ast.walk(stmt):
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
                if not isinstance(node.right, ast.Constant) or not isinstance(
                    node.right.value, str
                ):
                    continue
                left = node.left
                if (
                    isinstance(left, ast.Call)
                    and getattr(left.func, "id", None) == "get_data_dir"
                ):
                    folders.add(node.right.value)
                if (
                    isinstance(left, ast.BinOp)
                    and getattr(left.right, "value", None) == "data"
                ):
                    folders.add(node.right.value)
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                literals.add(node.value)
    found = set()
    for data in files:
        if not data.startswith("data/"):
            continue
        name = Path(data).name
        relative = data.removeprefix("data/")
        json_seed = data.endswith(".json") and (
            name in literals or relative.removesuffix(".json") in literals
        )
        document = name in literals and (
            Path(relative).parent.as_posix() in folders
            or (relative.startswith("docs/") and "load_manual_pages" in used)
        )
        if data in literals or relative in literals or json_seed or document:
            found.add(data)
    for folder in ("skills", "unit-08/skills", "mp04_samples"):
        if folder in folders or f"data/{folder}" in literals:
            found.update(p for p in files if p.startswith(f"data/{folder}/"))
    return found


def notebook_images(nb_paths: set[str], image_pool: set[str]) -> set[str]:
    """Return all SVG image assets referenced inside markdown cells of the given notebooks."""
    img_html_re = re.compile(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', re.I)
    img_md_re = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
    found: set[str] = set()
    for rel in nb_paths:
        if not rel.endswith(".ipynb"):
            continue
        nb_file = ROOT / rel
        nb = json.loads(nb_file.read_text(encoding="utf-8"))
        for cell in nb.get("cells", []):
            if cell.get("cell_type") != "markdown":
                continue
            src = "".join(cell.get("source", []))
            urls = [m.group(1) for m in img_html_re.finditer(src)] + [
                m.group(1).split()[0] for m in img_md_re.finditer(src)
            ]
            for url in urls:
                if url.startswith(("http://", "https://", "data:")):
                    continue
                resolved = (nb_file.parent / url).resolve()
                if resolved.is_relative_to(ROOT):
                    cand = resolved.relative_to(ROOT).as_posix()
                    if cand in image_pool:
                        found.add(cand)
    return found


def resolve(page: str, files: set[str], daypilot: set[str], image_pool: set[str]) -> dict:
    source = (WEB / page).read_text(encoding="utf-8")
    # Generated links must never be rediscovered as dependencies during a rebuild.
    source = re.sub(
        r"<!-- lesson-downloads -->.*?<!-- /lesson-downloads -->",
        "",
        source,
        flags=re.DOTALL,
    )
    soup = BeautifulSoup(source, "html.parser")
    books = notebooks(page, soup, files)
    is_project = bool(
        re.fullmatch(r"post-mid/unit-15/(?:index|(?:0[5-9]|1[0-2])-[^/]+)\.html", page)
    )
    # Overview links describe the rest of the unit, not prerequisites for the overview.
    text = ""
    if not page.endswith("/index.html"):
        text = soup.get_text()
        text += "\n" + "\n".join(a["href"] for a in soup.find_all("a", href=True))
        text += reading_guide_rows().get(page, "")
    direct = resources(text, files)
    if page in STREAMLIT_APPS:
        direct.add(STREAMLIT_APPS[page])
    optional = OPTIONAL_APPS.get(page)
    if optional and optional in files:
        direct.add(optional)
    # One mini-project can have multiple apps and independently named starters.
    if match := re.match(r"(mp\d+)-", Path(page).name):
        prefixes = (f"apps/mini-projects/{match[1]}_", f"apps-student/mini-projects/{match[1]}_")
        direct.update(
            p for p in files if p.startswith(prefixes) and p.endswith(".py")
        )
    if is_project:
        direct.update(
            p for p in daypilot if p in text or p.removeprefix("apps/daypilot/") in text
        )
    if page.startswith("appendix/") and "alembic.ini" in text:
        direct.update(p for p in files if p.startswith("appendix/alembic"))
    if page.startswith("appendix/") and 'APP_ROOT / "uv.lock"' in text:
        direct.add("appendix/uv.lock")
    helpers = set()
    if page.startswith("appendix/") and (books or direct):
        # Ship the whole helper package, including modules used via dynamic imports.
        helpers.update(
            p
            for p in files
            if p.startswith("appendix/src/appendix_lab/") and p.endswith(".py")
        )
    needed = set(books) | direct | helpers
    scan_seeds = set(needed)
    for badge in soup.select(".badge-nb"):
        for sol in re.findall(r"(?:appendix/)?notebooks/[\w./-]+\.ipynb", badge.get_text()):
            if sol in files:
                scan_seeds.add(sol)
    if page in SPECIAL_NOTEBOOKS and SPECIAL_NOTEBOOKS[page] in files:
        scan_seeds.add(SPECIAL_NOTEBOOKS[page])
    pending = scan_seeds.copy()
    used = set()
    trees = []
    while pending:
        path = pending.pop()
        if not path.endswith((".ipynb", ".py")) or path.startswith("apps/daypilot/"):
            continue
        raw, tree = python_source(path)
        trees.append(tree)
        deps = imports(path, tree, files)
        helpers.update(deps)
        if path not in helpers:
            used.update(n.id for n in ast.walk(tree) if isinstance(n, ast.Name))
            used.update(n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute))
            if path != "scripts/doctor.py":
                deps.update(resources(raw, files, bare_names=path.endswith(".ipynb")))
            if path.startswith("apps/mini-projects/"):
                starter = path.replace("apps/", "apps-student/").replace(
                    "_app.py", ".py"
                )
                starter = starter.removesuffix(".py") + "_starter.py"
                if starter in files:
                    deps.add(starter)
            deps.update(app_calls(tree))
            if path.endswith(("/care_agent_api.py", "/care_agent_api_lite.py")):
                deps.add("apps/unit-09/static/index.html")
            if path.endswith("/01_multiturn_sim_and_gepa_studio.py"):
                deps.add("data/unit-11/gepa_precomputed_run.json")
        non_sol_deps = {d for d in deps if not is_solution_notebook(d)}
        pending.update(deps - scan_seeds)
        scan_seeds.update(deps)
        needed.update(non_sol_deps)
    for tree in trees:
        needed.update(datasets(tree, files, used))
    needed = {p for p in needed if not is_solution_notebook(p)}
    missing = needed - files - daypilot
    if missing:
        raise FileNotFoundError(f"{page}: {sorted(missing)}")
    py = {p for p in needed - helpers if p.endswith(".py")}
    data = {p for p in needed if p.startswith("data/")}
    imgs = notebook_images(set(books), image_pool)
    return {
        "web_rel_path": page,
        "notebooks": books,
        "py_files": sorted(py),
        "helper_files": sorted(helpers),
        "data_files": sorted(data),
        "image_files": sorted(imgs),
        "extra_files": sorted(needed - set(books) - py - helpers - data - imgs),
        "daypilot_zip": DAYPILOT if is_project else None,
    }


def web_file_rel(path: str) -> str:
    return "/".join(
        ("_dot_" + part[1:] if part.startswith(".") else part)
        for part in path.split("/")
    )


def build_zip(target: Path, files: set[str], contents: dict[str, bytes]) -> int:
    with zipfile.ZipFile(target, "w") as archive:
        for path in sorted(files):
            info = zipfile.ZipInfo(path, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(
                info,
                contents[path],
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=9,
            )
    return target.stat().st_size


def main() -> None:
    python_source.cache_clear()
    assignment.cache_clear()
    reading_guide_rows.cache_clear()
    all_files, bundles = inventory()
    image_pool = collect("web/assets/images/*.svg", "appendix/assets/images/*.svg")
    # Keep individual files/ endpoint lean without duplicating web/assets/images/*.svg into downloads/files/
    bundles[APPENDIX] = bundles[APPENDIX] | collect("appendix/assets/images/*.svg")
    all_files = all_files - image_pool

    lessons = {}
    for page in lesson_pages():
        lesson_id = page.removesuffix(".html").replace("/", "--")
        lesson = resolve(page, all_files, bundles[DAYPILOT], image_pool)
        lessons[lesson_id] = lesson
    for lesson in lessons.values():
        for key in ("py_files", "extra_files"):
            all_files.update(p for p in lesson[key] if p.startswith("apps/daypilot/"))

    instructor_notebooks = {p for p in all_files if is_solution_notebook(p)}
    public_files = {p for p in all_files if not is_solution_notebook(p)}

    contents = {}
    for path in sorted(all_files | bundles[DAYPILOT] | image_pool):
        fp = ROOT / path
        contents[path] = check_no_secrets(fp)

    student_project_contents = dict(contents)
    student_project_contents["README.md"] = STUDENT_README.encode("utf-8")
    student_project_contents[".env"] = contents[".env.example"]

    student_project_members = (
        {p for p in (public_files | bundles[DAYPILOT] | image_pool) if not is_solution_notebook(p)}
        | {"README.md", ".env"}
    )
    bundles[CORE] = bundles[CORE] | {"README.md", ".env"}
    bundles[STUDENT_PROJECT] = student_project_members

    INSTRUCTOR_OUT.parent.mkdir(parents=True, exist_ok=True)
    instructor_members = instructor_notebooks | image_pool
    instructor_zip_size = build_zip(INSTRUCTOR_OUT, instructor_members, contents)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT_DIR) as tmp:
        stage = Path(tmp)
        (stage / "lessons").mkdir()
        for path in sorted(public_files):
            target = stage / "files" / web_file_rel(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(contents[path])
        sizes = {
            name: build_zip(stage / name, members, student_project_contents)
            for name, members in bundles.items()
        }
        for lesson_id, lesson in lessons.items():
            members = {
                p
                for key in (
                    "notebooks",
                    "py_files",
                    "helper_files",
                    "data_files",
                    "image_files",
                    "extra_files",
                )
                for p in lesson[key]
                if not is_solution_notebook(p)
            }
            lesson["file_sizes"] = {p: len(contents[p]) for p in sorted(members)}
            name = f"lessons/{lesson_id}.zip" if members else None
            lesson["lesson_zip"] = name
            lesson["lesson_zip_size"] = (
                build_zip(stage / name, members, contents) if name else 0
            )
            lesson["daypilot_zip_size"] = (
                sizes[DAYPILOT] if lesson["daypilot_zip"] else 0
            )
        manifest = {
            "bundles": sizes,
            "files": {p: len(contents[p]) for p in sorted(public_files)},
            "lessons": lessons,
        }
        output = stage / "manifest.json"
        output.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        check_no_secrets(output)
        for path in stage.iterdir():
            destination = OUT_DIR / path.name
            if destination.is_dir():
                shutil.rmtree(destination)
            path.replace(destination)
        for name in OLD_BUNDLES:
            (OUT_DIR / name).unlink(missing_ok=True)
    print(
        f"Published {len(public_files)} public files (0 solution notebooks on web), "
        f"{len(lessons)} pages, {sum(bool(item['lesson_zip']) for item in lessons.values())} lesson ZIPs, "
        f"{len(bundles)} web bundles (student workspace={sizes[STUDENT_PROJECT]/1024/1024:.2f} MB), "
        f"and local instructor bundle {INSTRUCTOR_OUT.relative_to(ROOT)} "
        f"({len(instructor_notebooks)} notebooks, {instructor_zip_size/1024/1024:.2f} MB)."
    )


if __name__ == "__main__":
    main()
