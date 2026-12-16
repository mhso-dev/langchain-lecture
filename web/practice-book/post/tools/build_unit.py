"""단원 한 개를 처음부터 다시 만듭니다: 뼈대 → 참조 노트북 실행 → 증거 로그 → 페이지 → 다운로드 묶음.

노트북과 검사기는 실제 OpenAI 모델을 부릅니다. OPENAI_API_KEY가 환경에 있어야 하고, 실행할 때마다 API 사용량이 듭니다.
키 값은 어떤 산출물에도 남기지 않습니다. 노트북 출력과 증거 로그에 키 모양(sk-…)이 보이면 빌드를 멈춥니다.

실행 (저장소 루트에서):
    uv run python web/practice-book/post/tools/build_unit.py unit-07
    uv run python web/practice-book/post/tools/build_unit.py unit-07 --pages-only   # 페이지만 다시
    uv run python web/practice-book/post/tools/build_unit.py unit-07 --skip-notebook --evidence check_no_key
                                                    # 노트북은 그대로 두고, 고른 증거 로그만 다시(쉼표로 여러 개)
    uv run python web/practice-book/post/tools/build_unit.py unit-07 --markdown-only --evidence none
                                                    # 노트북의 설명 글만 원본과 맞춤(코드·출력은 그대로, 모델 호출 없음)

화면 캡처(PNG)는 Playwright가 필요해 따로 찍습니다: tools/shoot_unitXX.py (tools/shotkit.py 설명 참고)
"""

from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import nbformat
from nbclient import NotebookClient

TOOLS = Path(__file__).resolve().parent
POST = TOOLS.parent
REPO = POST.parents[2]
sys.path.insert(0, str(TOOLS))

import make_starter  # noqa: E402
import pagekit  # noqa: E402
from unit_meta import META  # noqa: E402


# ---------------------------------------------------------------------------
# 노트북: tools/notebooks/<unit>_reference.py ('# %%' 셀 구분) → 실행된 reference.ipynb + 빈 workbook.ipynb
# ---------------------------------------------------------------------------
def py_to_cells(text: str) -> list:
    cells, kind, buf = [], None, []

    def flush() -> None:
        if kind is None:
            return
        body = "\n".join(buf).strip("\n")
        if not body:
            return
        if kind == "markdown":
            body = "\n".join(re.sub(r"^# ?", "", line) for line in body.splitlines())
            cells.append(nbformat.v4.new_markdown_cell(body))
        else:
            # 최상위 await는 노트북에서만 허용되므로 .py 원본에는 해당 셀을 원시 문자열로 보관합니다.
            if kind == "async":
                body = ast.literal_eval(body).strip("\n")
                compile(body, "<notebook cell>", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
            cells.append(nbformat.v4.new_code_cell(body))

    for line in text.splitlines():
        if line.startswith("# %%"):
            flush()
            kind = "markdown" if "[markdown]" in line else "async" if "[async]" in line else "code"
            buf = []
        else:
            buf.append(line)
    flush()
    return cells


def build_notebook(unit: str) -> None:
    src = TOOLS / "notebooks" / f"{unit.replace('-', '')}_reference.py"
    if not src.exists():
        return
    nb = nbformat.v4.new_notebook(cells=py_to_cells(src.read_text(encoding="utf-8")))
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python"}
    sol_dir = POST / unit / "solution"
    env = {**os.environ, "PYTHONWARNINGS": "ignore", "LANGSMITH_TRACING": "false"}
    old = dict(os.environ)
    os.environ.update(env)
    try:
        NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(sol_dir)}}).execute()
    finally:
        os.environ.clear()
        os.environ.update(old)
    for cell in nb.cells:  # 저장 규약: stdout과 실행 결과만 남깁니다(stderr 잡음 제거)
        if cell.cell_type == "code":
            cell.outputs = [o for o in cell.outputs if not (o.output_type == "stream" and o.name == "stderr")]
            cell.metadata = {}
    for i, cell in enumerate(nb.cells):
        cell["id"] = f"cell-{i:03d}"
    assert_no_secret(nbformat.writes(nb), f"{unit} reference.ipynb")
    nbformat.write(nb, sol_dir / "reference.ipynb")
    n_code = sum(1 for c in nb.cells if c.cell_type == "code")
    n_out = sum(1 for c in nb.cells if c.cell_type == "code" and c.outputs)
    print(f"{unit}: reference.ipynb 실행 완료 — 코드 셀 {n_code}개 중 출력 있는 셀 {n_out}개, 오류 0건")

    work = nbformat.v4.new_notebook(cells=py_to_cells(src.read_text(encoding="utf-8")), metadata=nb.metadata)
    note = META[unit].get("workbook_note")
    if note:
        work.cells.insert(0, nbformat.v4.new_markdown_cell(note))
    for i, cell in enumerate(work.cells):
        cell["id"] = f"cell-{i:03d}"
    nbformat.write(work, POST / unit / "starter" / "workbook.ipynb")


# ---------------------------------------------------------------------------
# 증거 로그: 인수 기준 검사기 등을 실제로 돌린 출력을 evidence/*.txt로 남깁니다
# ---------------------------------------------------------------------------
def sync_markdown(unit: str) -> None:
    """설명 글만 고쳤을 때: 코드 셀과 출력은 그대로 두고 마크다운 셀만 원본에서 다시 가져옵니다(모델을 다시 부르지 않습니다)."""
    src = TOOLS / "notebooks" / f"{unit.replace('-', '')}_reference.py"
    path = POST / unit / "solution" / "reference.ipynb"
    fresh = py_to_cells(src.read_text(encoding="utf-8"))
    nb = nbformat.read(path, as_version=4)
    if [c.cell_type for c in fresh] != [c.cell_type for c in nb.cells] or any(
            a.source != b.source for a, b in zip(fresh, nb.cells) if a.cell_type == "code"):
        raise SystemExit(f"중단: {unit} 노트북의 코드 셀이 원본과 다릅니다. 설명만 고친 것이 아니면 노트북을 다시 실행해야 합니다.")
    for old, new in zip(nb.cells, fresh):
        if old.cell_type == "markdown":
            old.source = new.source
    nbformat.write(nb, path)
    work = nbformat.v4.new_notebook(cells=fresh, metadata=nb.metadata)
    note = META[unit].get("workbook_note")
    if note:
        work.cells.insert(0, nbformat.v4.new_markdown_cell(note))
    for i, cell in enumerate(work.cells):
        cell["id"] = f"cell-{i:03d}"
    nbformat.write(work, POST / unit / "starter" / "workbook.ipynb")
    print(f"{unit}: reference.ipynb · workbook.ipynb — 설명 셀만 원본과 맞춤(코드와 출력은 그대로)")


def build_evidence(unit: str, only: set[str] | None = None) -> None:
    out_dir = POST / unit / "evidence"
    out_dir.mkdir(exist_ok=True)
    for name, cmd in META[unit].get("evidence", {}).items():
        if only is not None and name not in only:
            continue
        env = {**os.environ, "PYTHONWARNINGS": "ignore", "LANGSMITH_TRACING": "false", "PYTHONDONTWRITEBYTECODE": "1"}
        no_key = cmd[0] == "{nokey}"  # 키가 없을 때 어떻게 실패하는지 남기는 증거: OPENAI_API_KEY를 뺀 환경으로 실행합니다
        if no_key:
            cmd = cmd[1:]
            env.pop("OPENAI_API_KEY", None)
        argv = [sys.executable if part == "{python}" else part.replace("{unit}", str(POST / unit)) for part in cmd]
        # 키 없는 실행은 .env가 없는 빈 임시 폴더에서 돌립니다(저장소 루트의 .env를 읽어 버리면 증거가 되지 않습니다)
        with tempfile.TemporaryDirectory() as empty:
            proc = subprocess.run(argv, cwd=empty if no_key else str(REPO), capture_output=True, text=True, env=env, timeout=1800)
        shown = " ".join("uv run python" if part == "{python}" else part.replace("{unit}", f"web/practice-book/post/{unit}") for part in cmd)
        if no_key:
            shown = "env -u OPENAI_API_KEY " + shown + "   # 환경변수에도 .env에도 키가 없는 상태"
        text = f"$ {shown}\n{proc.stdout}"
        if proc.returncode != 0:
            text += f"(종료 코드 {proc.returncode})\n"
        text = text.replace(str(REPO) + "/", "")
        assert_no_secret(text, f"{unit} evidence/{name}.txt")
        (out_dir / f"{name}.txt").write_text(text, encoding="utf-8")
        print(f"{unit}: evidence/{name}.txt — 종료 코드 {proc.returncode}, {len(proc.stdout.splitlines())}줄")


# ---------------------------------------------------------------------------
# 다운로드 묶음: data/ + 단원 폴더(starter 또는 solution)를 같은 상대 경로로 담습니다
# ---------------------------------------------------------------------------
SECRET = re.compile(r"sk-[A-Za-z0-9_\-]{16,}")


def assert_no_secret(text: str, where: str) -> None:
    if SECRET.search(text):
        raise SystemExit(f"중단: {where}에 API 키 모양의 문자열이 있습니다. 산출물을 지우고 원인을 고치세요.")


SKIP = {"__pycache__", ".pytest_cache", ".DS_Store", ".ipynb_checkpoints"}
SKIP_NAMES = {".env", ".env.check", ".env.nb", ".env.shots"}  # 비밀이 든 파일과 백업 덤프는 묶음·목록에 넣지 않습니다


def _skipped(path: Path) -> bool:
    return bool(set(path.parts) & SKIP) or path.name in SKIP_NAMES or path.name.endswith((".pyc", ".db-wal", ".db-shm", ".dump"))


def _add_tree(zf: zipfile.ZipFile, folder: Path, arc_root: str) -> int:
    count = 0
    for path in sorted(folder.rglob("*")):
        if path.is_file() and not _skipped(path) and not (folder.name == "data" and path.name == "index.html"):  # 데이터 안내 페이지는 묶음에 넣지 않습니다
            info = zipfile.ZipInfo(f"{arc_root}/{path.relative_to(folder).as_posix()}", date_time=(2027, 4, 8, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if path.suffix == ".sh" else 0o644) << 16
            zf.writestr(info, path.read_bytes())
            count += 1
    return count


def build_zips(unit: str) -> None:
    out_dir = POST / unit / "downloads"
    out_dir.mkdir(exist_ok=True)
    for kind in ("starter", "solution"):
        target = out_dir / f"post-{unit}-{kind}.zip"
        with zipfile.ZipFile(target, "w") as zf:
            n = _add_tree(zf, POST / "data", "practice-post/data")
            n += _add_tree(zf, POST / unit / kind, f"practice-post/{unit}/{kind}")
        print(f"{unit}: downloads/{target.name} — 파일 {n}개, {target.stat().st_size // 1024} KB")


# ---------------------------------------------------------------------------
# 페이지: tools/pages/<unit>/*.body.html + 실행된 노트북 → index · mission · solution
# ---------------------------------------------------------------------------
def _fill(body: str, unit: str) -> str:
    """본문 조각 안의 {{evidence:이름}} · {{shot:파일|주소|설명}} · {{file:경로}} 자리를 실제 내용으로 바꿉니다."""

    def evidence(m: re.Match) -> str:
        name, _, opts = m.group(1).partition("|")
        text = (POST / unit / "evidence" / f"{name}.txt").read_text(encoding="utf-8")
        if opts.startswith("grep="):
            keys = opts[5:].split(",")
            lines = text.splitlines()
            text = "\n".join(line for i, line in enumerate(lines) if i == 0 or any(k in line for k in keys))
        elif opts.startswith("head="):
            text = "\n".join(text.splitlines()[: int(opts[5:])])
        elif opts.startswith("tail="):
            lines = text.splitlines()
            text = "\n".join(lines[:1] + ["…"] + lines[-int(opts[5:]):])
        return pagekit.output_block(text, f"▶ 실제 실행 결과 · evidence/{name}.txt", max_lines=400)

    def shot(m: re.Match) -> str:
        file, url, caption = m.group(1).split("|", 2)
        return pagekit.shot_card(f"screenshots/{file}", url, caption)

    def file(m: re.Match) -> str:
        rel, _, label = m.group(1).partition("|")
        return pagekit.code_block(label or rel, (POST / unit / rel).read_text(encoding="utf-8").rstrip("\n"))

    def stage(m: re.Match) -> str:
        no, title, src = (m.group(1).split("|") + ["", ""])[:3]
        src_html = f'<span class="pb-stage-src">{src}</span>' if src else ""
        return (f'<section class="pb-stage" id="{no.lower()}">\n<h3><span class="pb-stage-no">{no}</span>{title}{src_html}</h3>'
                f"{m.group(2)}</section>")

    def sh(m: re.Match) -> str:
        label, _, text = m.group(1).partition("\n")
        return pagekit.code_block(label.strip() or "터미널 (저장소 루트에서)", text.strip("\n"))

    def downloads(_: re.Match) -> str:
        items = []
        for kind, label, cls in (("starter", "학생용 뼈대 묶음", "primary"), ("solution", "해설용 완성본 묶음", "")):
            z = POST / unit / "downloads" / f"post-{unit}-{kind}.zip"
            if z.exists():
                items.append(f'<a class="{cls}" href="downloads/{z.name}" download>⬇ {label} <small>{z.name} · {max(1, z.stat().st_size // 1024)} KB</small></a>')
        for rel, label in (("starter/workbook.ipynb", "학생용 작성 노트북"), ("solution/reference.ipynb", "실행된 해설 노트북")):
            if (POST / unit / rel).exists():
                items.append(f'<a href="{rel}" download>⬇ {label} <small>{rel}</small></a>')
        items.append('<a href="../data/index.html">📂 실습 데이터 안내</a>')
        return '<div class="pb-dl">' + "".join(items) + "</div>"

    def pager(m: re.Match) -> str:
        ph, pl, nh, nl = m.group(1).split("|")
        return (f'<nav class="pb-pager"><a href="{ph}"><small>← 이전</small>{pl}</a>'
                f'<a class="next" href="{nh}"><small>다음 →</small>{nl}</a></nav>')

    body = re.sub(r"\{\{stage:([^}]+)\}\}(.*?)\{\{/stage\}\}", stage, body, flags=re.S)
    body = re.sub(r"\{\{check\}\}(.*?)\{\{/check\}\}", r'<div class="pb-check"><strong>인수 기준</strong>\1</div>', body, flags=re.S)
    body = re.sub(r"\{\{sh\|(.*?)\{\{/sh\}\}", sh, body, flags=re.S)
    body = re.sub(r"\{\{downloads\}\}", downloads, body)
    body = re.sub(r"\{\{pager:([^}]+)\}\}", pager, body)
    body = re.sub(r"\{\{evidence:([^}]+)\}\}", evidence, body)
    body = re.sub(r"\{\{shot:([^}]+)\}\}", shot, body)
    body = re.sub(r"\{\{file:([^}]+)\}\}", file, body)
    return body


def build_pages(unit: str) -> None:
    meta = META[unit]
    src_dir = TOOLS / "pages" / unit
    for tab in ("index", "mission"):
        frag = src_dir / f"{tab}.body.html"
        if frag.exists():
            pagekit.write_page(f"{unit}/{tab}.html", title=f"{meta['label']} {meta['title']} · {dict(pagekit.TABS)[tab]}",
                               unit=unit, tab=tab, body=_fill(frag.read_text(encoding="utf-8"), unit))
    head = _fill((src_dir / "solution.head.html").read_text(encoding="utf-8"), unit)
    tail_path = src_dir / "solution.tail.html"
    tail = _fill(tail_path.read_text(encoding="utf-8"), unit) if tail_path.exists() else ""
    nb_path = POST / unit / "solution" / "reference.ipynb"
    nb_html = pagekit.render_notebook(nb_path) if nb_path.exists() else ""
    pagekit.write_page(f"{unit}/solution.html", title=f"{meta['label']} {meta['title']} · 해설", unit=unit, tab="solution",
                       body=head + "\n" + nb_html + "\n" + tail)
    print(f"{unit}: index.html · mission.html · solution.html 작성")


def main() -> None:
    unit = sys.argv[1]
    pages_only = "--pages-only" in sys.argv
    only = set(sys.argv[sys.argv.index("--evidence") + 1].split(",")) if "--evidence" in sys.argv else None
    if not pages_only:
        make_starter.build_unit(unit)
        if "--markdown-only" in sys.argv:
            sync_markdown(unit)
        elif "--skip-notebook" not in sys.argv:
            build_notebook(unit)
        build_evidence(unit, only)
        build_zips(unit)
    build_pages(unit)
    listing = sorted(p.relative_to(POST / unit).as_posix() for p in (POST / unit).rglob("*")
                     if p.is_file() and not _skipped(p))
    (POST / unit / "FILES.json").write_text(json.dumps(listing, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
