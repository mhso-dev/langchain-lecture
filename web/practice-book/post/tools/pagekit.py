"""별책 페이지 틀. 본문 조각(tools/pages/**.body.html)과 실행된 노트북을 받아 완성 HTML을 씁니다."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

import mistune

POST = Path(__file__).resolve().parents[1]
UNITS = [
    ("unit-07", "Unit 07·10", "장비 대여 데스크 에이전트"),
    ("unit-10b", "Unit 09", "자막 검수 Deep Agent"),
    ("unit-11", "Unit 12·14", "사고에서 회귀 게이트까지"),
    ("unit-09", "Unit 13", "편성 변경 승인 API"),
    ("unit-10", "Unit 14", "배포·복구 훈련"),
    ("unit-12", "Unit 15", "요구사항에서 인수인계 보드까지"),
]
TABS = [("index", "개요"), ("mission", "미션"), ("solution", "해설")]
_md = mistune.create_markdown(escape=False, plugins=["table", "strikethrough"])


def chrome(*, title: str, unit: str | None, tab: str, body: str, root: str) -> str:
    """root: 이 페이지에서 post/ 폴더까지의 상대 경로('' 또는 '../')."""
    site = root + "../../"  # web/
    unit_links = "".join(
        f'<a href="{root}{key}/index.html"{" class=\'on\'" if key == unit else ""}>{label}</a>' for key, label, _ in UNITS)
    data_on = " class='on'" if unit == "data" else ""
    tabs = ""
    if unit and unit != "data":
        tabs = '<nav class="pb-tabs">' + "".join(
            f'<a href="{root}{unit}/{key}.html"{" class=\'on\'" if key == tab else ""}>{label}</a>' for key, label in TABS) + "</nav>"
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)} — 후반부 별책 · 한경 × 토스뱅크 LLM 과정</title>
  <link rel="stylesheet" href="{site}assets/css/style.css" />
  <link rel="stylesheet" href="{root}assets/practice.css" />
</head>
<body>
  <header class="pb-topbar">
    <div class="pb-topbar-inner">
      <a class="pb-brand" href="{root}index.html">후반부 별책<small>달빛미디어센터 제작 미션</small></a>
      <nav class="pb-units"><a href="{root}data/index.html"{data_on}>데이터</a>{unit_links}</nav>
    </div>
    {tabs}
  </header>
  <main class="content-wrap pb-main">
{body}
    <footer class="pb-footer">
      <span>수업용 합성 데이터 · 달빛미디어센터는 가상 기관입니다 · 기준일 2027-04-08</span>
      <span><a href="{root}index.html">별책 홈</a> · <a href="{site}post-mid/reading-guide.html">본 교재 후반부 목차</a></span>
    </footer>
  </main>
</body>
</html>
"""


def write_page(rel: str, *, title: str, unit: str | None, tab: str, body: str) -> Path:
    path = POST / rel
    root = "../" * (len(Path(rel).parts) - 1)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(chrome(title=title, unit=unit, tab=tab, body=body, root=root), encoding="utf-8")
    return path


def code_block(label: str, code: str) -> str:
    return (f'<div class="code-block-header"><span>{html.escape(label)}</span></div>\n'
            f"<pre><code>{html.escape(code)}</code></pre>")


def output_block(text: str, label: str = "▶ 실행 결과 (stdout)", max_lines: int = 70) -> str:
    lines = text.rstrip("\n").splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f"… (이하 {len(lines) - max_lines}줄 생략 — 전체는 노트북·증거 파일에서 확인)"]
    return ('<div class="nb-output">\n'
            f'  <div class="nb-output-header"><span>{html.escape(label)}</span></div>\n'
            f'  <pre class="nb-output-pre"><code>{html.escape(chr(10).join(lines))}</code></pre>\n</div>')


def shot_card(src: str, url_label: str, caption: str) -> str:
    return f"""<figure class="screenshot-card">
  <div class="screenshot-bar">
    <span class="screenshot-dot red"></span><span class="screenshot-dot yellow"></span><span class="screenshot-dot green"></span>
    <span class="screenshot-url">{html.escape(url_label)}</span>
  </div>
  <img src="{src}" alt="{html.escape(re.sub('<[^>]+>', '', caption))}" loading="lazy" />
  <figcaption class="diagram-caption">{caption}</figcaption>
</figure>"""


def render_markdown(text: str) -> str:
    return _md(text)


def render_notebook(nb_path: Path) -> str:
    """실행된 노트북을 본문 HTML로 옮깁니다. 코드 셀의 출력은 저장된 그대로(stdout·실행 결과) 붙입니다."""
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    parts: list[str] = []
    n = 0
    for cell in nb["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] == "markdown":
            parts.append(render_markdown(src))
            continue
        n += 1
        parts.append(code_block(f"Python · 셀 {n}", src))
        chunks = []
        for out in cell.get("outputs", []):
            if out["output_type"] == "stream" and out.get("name") == "stdout":
                chunks.append("".join(out["text"]))
            elif out["output_type"] in ("execute_result", "display_data"):
                chunks.append("".join(out["data"].get("text/plain", "")))
            elif out["output_type"] == "error":
                chunks.append(f"{out['ename']}: {out['evalue']}")
        if "".join(chunks).strip():
            parts.append(output_block("\n".join(c.rstrip("\n") for c in chunks), f"▶ 노트북 실행 결과 (셀 {n})"))
    return "\n".join(parts)
