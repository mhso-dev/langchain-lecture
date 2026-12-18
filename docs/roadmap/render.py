"""Run with Python 3 to build the standalone orientation deck from deck.json."""
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
deck = json.loads((HERE / "deck.json").read_text())
slides = deck["slides"]
weeks = [row[0] for s in slides if s["layout"] == "weeks" for row in s["rows"]]
assert weeks == list(range(1, 25))


def diagram():
    parts = []
    for i, (label, caption) in enumerate([
        ("근거 찾기", "문서와 쪽수"), ("승인 받기", "도구와 권한"), ("배포하기", "평가와 복구")
    ]):
        x, y = 20 + 112*i, 360 - 152*i
        parts.append(f'<rect x="{x}" y="{y}" width="300" height="125" rx="16" fill="{["#d4e4ff","#98ebd1","#ffda93"][i]}"/>'
                     f'<text x="{x+20}" y="{y+54}" font-size="24">0{i+1}</text>'
                     f'<text x="{x+82}" y="{y+54}" font-size="33">{label}</text>'
                     f'<text x="{x+82}" y="{y+93}" font-size="23" font-weight="500">{caption}</text>')
    return '<svg viewBox="0 0 570 540" role="img" aria-label="문서 검색에서 승인과 배포까지 세 단계" fill="#10294a" font-weight="800">' + "".join(parts) + "</svg>"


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
        parts.append('<svg viewBox="0 0 960 16" aria-label="전체 960시간 중 각 구간의 시간 비율">' + "".join(bars) + "</svg>")
    elif layout == "weeks":
        parts.append('<div class="labels"><span>주차 · 수업일</span><span>이번 주에 배울 내용</span><span>직접 보여 줄 결과</span></div>')
    for idx, row in enumerate(s["rows"]):
        a, b, c, *d = [escape(str(cell)) for cell in row]
        if layout == "weeks":
            start = int(a)*5-4
            fields = f'<div class="week">{a}주<small>{start}~{start+4}일</small></div><div><b>{b}</b>{c}</div><div>{d[0]}</div>'
        elif layout == "case":
            fields = f'<div class="num">{a}</div><strong>{b}</strong><b>{c}</b><div>{d[0]}</div>'
        elif layout == "timeline":
            fields = f'<b style="border-color:var(--c{idx})">{a}</b><strong>{b}</strong><div>{c}</div><b>{d[0]}</b>'
        else:
            fields = f'<div class="num">{a}</div><b>{b}</b><div>{c}</div>'
        parts.append(f'<div class="row">{fields}</div>')
    return '<div class="body">' + "".join(parts) + '</div>'


pages = []
options = []
for i, slide in enumerate(slides, 1):
    kind = slide["layout"]
    tag, title, lead, foot, note = (escape(slide[key]) for key in ("tag", "title", "lead", "foot", "notes"))
    options.append(f'<option value="{i}">{i:02}　{tag}</option>')
    pages.append(f'''<section class="{kind} count{len(slide["rows"])}" id="s{i}">
<header><span>{tag}</span><span>{i:02} / {len(slides)}</span></header>
<h1>{title}</h1><p>{lead}</p>
{content(slide)}
<footer>{foot}</footer><aside hidden>{note}</aside></section>''')

template = (HERE / "template.html").read_text()
output = HERE.parents[1] / "web" / "roadmap.html"
output.write_text(template.replace("@TITLE@", escape(deck["title"])).replace("@PAGES@", "\n".join(pages))
                  .replace("@OPTIONS@", "\n".join(options)))
