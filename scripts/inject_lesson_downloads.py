"""Preview, check or apply the bounded lesson download cards from manifest.json."""

from __future__ import annotations

import argparse
import json
import os
import re
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote

WEB = Path(__file__).resolve().parents[1] / "web"
DOWNLOADS = WEB / "assets/downloads"
START = "<!-- lesson-downloads -->"
END = "<!-- /lesson-downloads -->"
SETUP_END = "<!-- /lesson-setup -->"
BLOCK = re.compile(r"\n?[ \t]*" + re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
LEAD = re.compile(
    r"""<p\b[^>]*\bclass=["'][^"']*\blesson-lead\b[^"']*["'][^>]*>.*?</p>""", re.DOTALL
)
BOOKS = {
    "notebooks-student": ("학생용", "✏️ 학생용 실습 노트북 (.ipynb)"),
    "notebooks": ("완성본", "📘 완성본 해설 노트북 (.ipynb)"),
    "notebooks-challenge": ("심화 도전", "🔥 심화 도전 노트북 (.ipynb)"),
}


def web_file_rel(path: str) -> str:
    return "/".join(
        ("_dot_" + part[1:] if part.startswith(".") else part)
        for part in path.split("/")
    )


def book_type(path: str) -> str:
    return path.removeprefix("appendix/").split("/")[0]


def file_type(path: str) -> str:
    if path.endswith(".ipynb"):
        return BOOKS[book_type(path)][0]
    if path.startswith("apps/daypilot/"):
        return "프로젝트 코드"
    if path.startswith("data/"):
        return "데이터"
    if path.endswith(".py"):
        if path.startswith("apps-student/"):
            return "내가 고칠 스타터 (.py)"
        if "/streamlit-example/" in path:
            return "화면 예제 (.py)"
        if path.startswith("tests/") or Path(path).name.startswith("test_"):
            return "테스트 코드 (.py)"
        if path.startswith(("src/langchain_lecture/", "appendix/src/appendix_lab/")):
            return "공용 도우미 (.py)"
        if path.startswith(("apps/", "appendix/apps/")):
            return "실행 앱 (.py)"
        return "실행 파일 (.py)"
    return "실습 자료"


def render(page: Path, lesson: dict) -> str:
    project = lesson["daypilot_zip"]
    archive = project or lesson["lesson_zip"]
    if not archive:
        return ""

    def link(
        target: str, label: str, style: str = "", download_name: str | None = None
    ) -> str:
        url = quote(Path(os.path.relpath(DOWNLOADS / target, page.parent)).as_posix())
        css = f' class="{style}"' if style else ""
        dl = f' download="{escape(download_name, quote=True)}"' if download_name else " download"
        return f'<a{css} href="{url}"{dl}>{escape(label)}</a>'

    def table(paths: list[str]) -> list[str]:
        rows = [
            '        <div class="table-wrap">',
            "          <table>",
            (
                '            <thead><tr><th scope="col">구분</th><th scope="col">파일 다운로드</th>'
                '<th scope="col">내 프로젝트의 저장 폴더</th></tr></thead>'
            ),
            "            <tbody>",
        ]
        for path in paths:
            parent = Path(path).parent
            folder = (
                "<code>langchain-lecture/</code> (프로젝트 루트)"
                if parent == Path(".")
                else f"<code>{escape(parent.as_posix())}/</code>"
            )
            fname = Path(path).name
            dl_name = fname if fname.startswith(".") or "/." in path or path.startswith(".") else None
            label = link("files/" + web_file_rel(path), fname, download_name=dl_name)
            rows.append(
                f"              <tr><td>{file_type(path)}</td><td>{label}</td>"
                f"<td>{folder}</td></tr>"
            )
        return rows + ["            </tbody>", "          </table>", "        </div>"]

    if project:
        archive_label = "🗂️ DayPilot 풀스택 프로젝트 (.zip)"
        guide = (
            "처음 실습할 때는 <strong>🗂️ DayPilot 풀스택 프로젝트(.zip)</strong> 하나만 받으세요. "
            "<code>langchain-lecture/</code> 프로젝트 루트에서 압축을 풀면 "
            "<code>apps/daypilot/</code> 폴더가 자동으로 생성됩니다."
        )
    else:
        archive_label = "🗂️ 이 강의 전체 파일 묶음 (.zip)"
        guide = (
            "처음 실습할 때는 <strong>🗂️ 이 강의 전체 파일 묶음(.zip)</strong> 하나만 받아 "
            "프로젝트 루트(<code>langchain-lecture/</code>)에 압축을 푸는 방법을 권장합니다. "
            "개별 파일로 받을 때는 <strong>학생용 노트북 → 실행·데이터 파일</strong> 순서로 "
            "아래 표의 저장 폴더에 넣고, 완성본 노트북은 막혔을 때 비교용으로 여세요"
            "(학생용과 완성본은 파일명이 같으므로 하나를 먼저 폴더로 옮긴 뒤 받으세요)."
        )
    lines = [
        f"      {START}",
        (
            '      <section class="download-hub lesson-download-box" id="lesson-downloads" '
            'aria-label="이 강의 실습 파일 및 데이터 다운로드">'
        ),
        '        <div class="download-hub-header">',
        '          <div class="download-hub-title">📦 이 강의 실습 파일 · 데이터 다운로드</div>',
        "        </div>",
        f'        <p class="download-hub-desc">{guide}</p>',
        '        <div class="download-primary-row">',
    ]
    primary, secondary = "btn-download-primary", "btn-download-sub"
    for path in lesson["notebooks"]:
        kind = book_type(path)
        style = primary if kind == "notebooks-student" else secondary
        lines.append("          " + link("files/" + web_file_rel(path), BOOKS[kind][1], style))
    lines.append(
        "          " + link(archive, archive_label, primary if project else secondary)
    )
    lines.append("        </div>")
    lines.append(
        '        <p class="download-overwrite-note"><span class="hl-red">⚠️ 주의: '
        "이미 풀고 있던 학생용 노트북이 있다면 다른 이름으로 복사해 둔 뒤 묶음 ZIP 압축을 푸세요. "
        "같은 이름의 파일은 새 파일로 덮어써집니다.</span></p>"
    )
    visible = (
        lesson["notebooks"]
        + lesson["py_files"]
        + lesson["data_files"]
        + lesson["extra_files"]
    )
    if visible:
        lines.append(
            '        <p style="margin-top: 1.25rem"><strong>파일별 다운로드 및 저장 폴더 안내</strong></p>'
        )
        lines.extend(table(visible))
    if lesson["helper_files"]:
        appendix = lesson["helper_files"][0].startswith("appendix/")
        bundle = "appendix-core-helpers.zip" if appendix else "course-core-helpers.zip"
        folder = "appendix/src/appendix_lab/" if appendix else "src/langchain_lecture/"
        lines.extend(
            [
                "        <details>",
                (
                    f"          <summary>공용 도우미 {len(lesson['helper_files'])}개 · 최초 환경 세팅"
                    f"(<code>{bundle}</code>)을 마쳤다면 생략 가능 · 개별 갱신 시 <code>{folder}</code>에 저장</summary>"
                ),
                *table(lesson["helper_files"]),
                "        </details>",
            ]
        )
    lines.append('        <div class="download-quickstart">')
    if visible:
        lines.append(
            "          <p>개별 파일은 <code>langchain-lecture/</code>를 기준으로 표의 "
            "<strong>저장 폴더</strong>에 넣으세요. 폴더가 없으면 먼저 만드세요. "
            "파일 이름이 같아도 저장 폴더가 다르면 각각 원래 이름으로 저장하세요.</p>"
        )
    if page.name == "01-variables-and-types.html":
        lines.append(
            "          <p>첫 실습에서 확인할 빈 폴더 <code>data/</code>도 만들어 두세요.</p>"
        )
    name = escape(Path(archive).name)
    lines.extend(
        [
            (
                "          <p>ZIP은 다운로드 폴더에 그대로 두고 <code>langchain-lecture/</code> "
                "프로젝트 루트에서 운영체제에 맞는 명령 하나만 실행하세요.</p>"
            ),
            f"          <div>macOS / Linux <code>unzip -o ~/Downloads/{name} -d .</code></div>",
            f'          <div>Windows PowerShell <code>Expand-Archive -Path "$HOME\\Downloads\\{name}" -DestinationPath . -Force</code></div>',
            "        </div>",
            "      </section>",
            f"      {END}",
        ]
    )
    return "\n".join(lines)


def inject(source: str, block: str) -> str:
    if source.count(START) != source.count(END) or source.count(START) > 1:
        raise ValueError("Unbalanced or duplicate download markers")
    clean = BLOCK.sub("", source)
    if START in clean or END in clean:
        raise ValueError("Misordered download markers")
    if not block:
        return clean
    if clean.count("<!-- lesson-setup -->") != clean.count(SETUP_END):
        raise ValueError("Unbalanced lesson setup")
    if SETUP_END in clean:
        end = clean.index(SETUP_END) + len(SETUP_END)
    else:
        anchor = LEAD.search(clean) or re.search(r"</h1>", clean)
        if not anchor:
            raise ValueError("No setup, lesson lead or h1")
        end = anchor.end()
    return clean[:end] + "\n" + block + clean[end:]


class CardCheck(HTMLParser):
    """Validate the actual rendered fragment before touching any lesson on disk."""

    def __init__(self, page: Path):
        super().__init__()
        self.page = page
        self.tags = []
        self.links = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        classes = attributes.get("class", "").split()
        if tag == "pre" or any(c.startswith("badge-") for c in classes):
            raise ValueError("Code block or lesson badge inside card")
        self.tags.append(tag)
        if tag == "a":
            url = unquote(attributes["href"])
            target = (self.page.parent / url).resolve()
            if (
                "download" not in attributes
                or not target.is_relative_to(DOWNLOADS)
                or not target.is_file()
            ):
                raise ValueError(f"Invalid download link {url}")
            self.links += 1

    def handle_endtag(self, tag):
        if not self.tags or self.tags.pop() != tag:
            raise ValueError(f"Unbalanced closing tag {tag}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview counts without writing",
    )
    mode.add_argument(
        "--check", action="store_true", help="Fail if a page would change"
    )
    mode.add_argument(
        "--apply",
        action="store_true",
        help="Update lesson HTML after validating every card",
    )
    args = parser.parse_args()
    manifest = json.loads((DOWNLOADS / "manifest.json").read_text(encoding="utf-8"))
    changes = {}
    links = cards = 0
    for lesson_id, lesson in manifest["lessons"].items():
        page = WEB / lesson["web_rel_path"]
        if not page.resolve().is_relative_to(WEB) or lesson_id != page.relative_to(
            WEB
        ).with_suffix("").as_posix().replace("/", "--"):
            raise ValueError(f"Invalid lesson path {page}")
        try:
            block = render(page, lesson)
            check = CardCheck(page)
            check.feed(block)
            check.close()
            if check.tags:
                raise ValueError(f"Unclosed tags {check.tags}")
            links += check.links
            cards += bool(block)
            source = page.read_text(encoding="utf-8")
            updated = inject(source, block)
            if inject(updated, block) != updated:
                raise ValueError("Card injection is not idempotent")
            if updated != source:
                changes[page] = updated
        except ValueError as exc:
            raise ValueError(f"{page}: {exc}") from exc
    if args.apply:
        for page, updated in changes.items():
            page.write_text(updated, encoding="utf-8")
    elif args.check:
        for page in changes:
            print(f"Out of date: {page.relative_to(WEB)}")
    action = "updated" if args.apply else "would change"
    print(
        f"{len(manifest['lessons'])} pages, {cards} cards, {links} valid links, "
        f"{len(changes)} pages {action}, 0 errors."
    )
    return int(args.check and bool(changes))


if __name__ == "__main__":
    raise SystemExit(main())
