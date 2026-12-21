"""슬라이드 명세의 setup을 웹 교재와 노트북 첫 제목 아래에 동기화한다.

python scripts/sync_lesson_setup.py [--check]
표지는 render_slide_decks.py로 생성하고 --check로 세 곳을 함께 검사한다.
"""

from __future__ import annotations

import argparse
import json
import re
import tomllib
from functools import cache
from pathlib import Path

import render_slide_decks as slides

START = "<!-- lesson-setup -->"
END = "<!-- /lesson-setup -->"


@cache
def locked(folder: Path) -> set[str]:
    lock = tomllib.loads((folder / "uv.lock").read_text(encoding="utf-8"))
    return {item["name"] for item in lock["package"]}


def blocks(spec: dict) -> tuple[str, str]:
    if not spec.get("setup"):
        return "", ""
    folder = slides.ROOT / (
        "appendix" if spec["rel_path"].startswith("appendix/") else "."
    )
    for package in spec["setup"].get("packages", []):
        if package.split("[")[0] not in locked(folder):
            raise ValueError(
                f"{spec['rel_path']} — {package} 패키지를 {folder}/uv.lock에서 찾을 수 없습니다."
            )
    title = slides.setup_title(spec)
    lines = slides.setup_lines(spec)
    if not spec["setup"].get("tools"):
        lines[1] += (
            "를 실행하세요. 이미 설치했다면 해당 폴더의 `.venv` 커널을 선택하세요."
        )
    paragraphs = "\n".join(f"        <p>{slides.inline_md(line)}</p>" for line in lines)
    web = f"""
      {START}
      <div class="callout callout-key lesson-setup">
        <div class="callout-title">{title}</div>
{paragraphs}
      </div>
      {END}"""
    quote = "\n>\n".join(f"> {line}" for line in lines)
    notebook = f"\n\n{START}\n> **{title}**\n>\n{quote}\n{END}"
    return web, notebook


def replace(text: str, header: str, block: str, prefix: str) -> str:
    if text.count(START) != text.count(END) or text.count(START) > 1:
        raise ValueError("설치 안내의 시작과 끝 표식을 확인하세요.")
    clean = re.sub(
        re.escape(prefix + START) + ".*?" + re.escape(END), "", text, flags=re.DOTALL
    )
    match = re.search(header, clean, re.MULTILINE)
    if START in clean or not match:
        raise ValueError("제목 또는 설치 안내 위치를 확인하세요.")
    return clean[: match.end()] + block + clean[match.end() :]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not slides.SPEC_ROOT.is_dir():
        parser.error("슬라이드 명세가 포함된 교재 저장소에서 실행하세요.")
    stale = []
    owners = {}
    count = 0

    def sync(path: Path, old: str, new: str) -> None:
        if old == new:
            return
        if args.check:
            stale.append(path)
        else:
            path.write_text(new, encoding="utf-8")

    for path in sorted(slides.SPEC_ROOT.rglob("*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        web = slides.WEB_DIR / spec["rel_path"]
        old = web.read_text(encoding="utf-8")
        if args.check:
            deck = slides.SLIDES_ROOT / spec["rel_path"]
            html = deck.read_text(encoding="utf-8")
            if (
                html.count('class="cover-setup"') != int(bool(spec.get("setup")))
                or slides.cover_setup(spec) not in html
            ):
                stale.append(deck)
        if not spec.get("setup") and START not in old:
            continue
        count += 1
        web_block, nb_block = blocks(spec)
        sync(web, old, replace(old, r"</h1>", web_block, "\n      "))
        for key in ("notebook_student", "notebook_complete"):
            for filename in re.findall(r"[\w./-]+\.ipynb", spec.get(key) or ""):
                nb = slides.ROOT / filename
                if nb in owners:
                    raise ValueError(f"{nb} 중복 안내 — {owners[nb]}, {path}")
                owners[nb] = path
                raw = nb.read_text(encoding="utf-8")
                doc = json.loads(raw)
                first = doc["cells"][0]
                if first["cell_type"] != "markdown":
                    raise ValueError(f"{nb} 첫 셀에 제목이 없습니다.")
                source = "".join(first["source"])
                updated = replace(source, r"^# [^\n]+", nb_block, "\n\n")
                if source != updated:
                    first["source"] = updated.splitlines(keepends=True)
                    sync(nb, raw, json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    for path in stale:
        print("동기화 필요", path.relative_to(slides.ROOT))
    print(f"설치 안내 {count}강 · 노트북 {len(owners)}개 · 불일치 {len(stale)}개")
    return int(bool(stale))


if __name__ == "__main__":
    raise SystemExit(main())
