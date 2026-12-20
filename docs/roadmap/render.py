"""Build the standalone orientation deck and its speaker view with Python 3."""
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
deck = json.loads((HERE / "deck.json").read_text())
slides = deck["slides"]
weeks = [s["week"] for s in slides if s["layout"] == "week"]
assert weeks == list(range(1, 25))
total = sum(s["seconds"] for s in slides)
assert 1200 <= total <= 1500


def clock(seconds):
    return f"{seconds // 60:02}:{seconds % 60:02}"


def diagram():
    parts = []
    for i, (label, caption) in enumerate([
        ("근거 찾기", "검색 전후 비교표"), ("도구 연결", "승인과 실행 기록"), ("서비스 배포", "시연과 복구 안내")
    ]):
        x, y = 12 + 100*i, 354 - 152*i
        parts.append(f'<rect x="{x}" y="{y}" width="350" height="133" rx="14" fill="{["#d4e4ff","#98ebd1","#ffda93"][i]}"/>'
                     f'<text x="{x+18}" y="{y+55}" font-size="28">0{i+1}</text>'
                     f'<text x="{x+80}" y="{y+55}" font-size="38">{label}</text>'
                     f'<text x="{x+80}" y="{y+102}" font-size="31" font-weight="500">{caption}</text>')
    return '<svg viewBox="0 0 570 540" role="img" aria-label="검색 결과 비교, 승인 확인, 서비스 배포" fill="#10294a" font-weight="800">' + "".join(parts) + "</svg>"


def content(s):
    layout = s["layout"]
    if layout == "cover":
        return diagram()
    parts = []
    if layout == "timeline":
        offset = 0
        bars = []
        for row in s["rows"]:
            width = int(row[-1].removesuffix("시간"))
            bars.append(f'<rect x="{offset}" width="{width}" height="16" fill="var(--c{len(bars)})"/>')
            offset += width
        assert offset == 960
        parts.append('<svg viewBox="0 0 960 16" role="img" aria-label="전체 960시간 중 각 구간의 시간 비율">' + "".join(bars) + "</svg>")
    elif layout == "jobs":
        parts.append('<div class="labels"><span>공고 원문 ↗</span><span>업무와 지원 요건 일부</span><span>수업에서 준비할 자료</span></div>')
    for idx, row in enumerate(s["rows"]):
        a, b, c, *d = [escape(str(cell)) for cell in row]
        if layout == "case":
            fields = f'<div class="num">{a}</div><strong>{b}</strong><b>{c}</b><div>{d[0]}</div>'
        elif layout == "timeline":
            fields = f'<b style="border-color:var(--c{idx})">{a}</b><strong>{b}</strong><div>{c}</div><b>{d[0]}</b>'
        elif layout == "jobs":
            label, url = s["sources"][idx]
            fields = f'<div><a href="{escape(url)}" target="_blank" rel="noopener" aria-label="{escape(label)}">{a} ↗</a><small>{b}</small></div><div>{c}</div><div>{d[0]}</div>'
        elif layout == "diagnose":
            fields = f'<div class="num">{a}</div><div><strong>{b}</strong>{c}</div><div class="solution"><strong>수정할 부분</strong>{d[0]}</div>'
        else:
            fields = f'<div class="num">{a}</div><b>{b}</b><div>{c}</div>'
        parts.append(f'<div class="row">{fields}</div>')
    if layout == "diagnose":
        parts.append('<button id="reveal" aria-expanded="false">어디를 고칠까요?　해설 보기 R</button>')
    return '<div class="body">' + "".join(parts) + '</div>'


pages = []
options = []
week_links = []
elapsed = 0
for i, slide in enumerate(slides, 1):
    kind = slide["layout"]
    tag, title, lead, foot, note = (escape(slide[key]) for key in ("tag", "title", "lead", "foot", "notes"))
    if "link" in slide:
        label, url = slide["link"]
        foot += f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(label)}</a>'
    duration = slide["seconds"]
    title_short = title.replace("\n", " ")
    if kind == "week":
        week = slide["week"]
        title_short = f"{week}주 · {title_short}"
        week_links.append(f'<a href="#s{i}">{week}주</a>')
        links = "".join(f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(label)} ↗</a>'
                        for label, url in slide["lessons"])
        note += (f'<div class="extra"><details><summary>{escape(slide["question"])}</summary>'
                 f'{escape(slide["answer"])}<pre><b>설명용 예시</b>{escape(slide["sample"])}</pre>'
                 f'</details><div class="lessons">관련 교재{links}</div>'
                 f'<a href="#weeks">↑ 주차 선택</a></div>')
    options.append(f'<option value="{i}">{i:02}　{title_short}</option>')
    pages.append(f'''<section class="{kind} count{len(slide["rows"])}" id="s{i}">
<header><span>{tag}</span><span>{i:02} / {len(slides)}</span></header>
<h1>{title}</h1><p>{lead}</p>
{content(slide)}
<footer>{foot}</footer>
<aside hidden><b>{clock(elapsed)} – {clock(elapsed + duration)}　·　{duration}초</b>{note}</aside></section>''')
    elapsed += duration

template = (HERE / "template.html").read_text()
output = HERE.parents[1] / "web" / "roadmap.html"
output.write_text(template.replace("@TITLE@", escape(deck["title"])).replace("@PAGES@", "\n".join(pages))
                  .replace("@WEEKS@", "".join(week_links))
                  .replace("@OPTIONS@", "\n".join(options)).replace("@TOTAL@", clock(total)))
