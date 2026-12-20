"""Generate the self-contained course roadmap and its speaker view."""
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEB = HERE.parents[1] / "web"
BASE = "https://hankyung-tossbank-llm-textbook.vercel.app/"
deck = json.loads((HERE / "deck.json").read_text())
weeks, phases = deck["weeks"], deck["phases"]
assert [w["week"] for w in weeks] == list(range(1, 25))
assert [day for a, b, *_ in phases for day in range(a, b + 1)] == list(range(1, 121))

# Original outline symbols. All share the same 48-unit drawing grid.
symbols = {
    "data": "M5 6h38v36H5z M5 17h38 M5 29h38 M18 6v36 M25 23h10 M25 35h6",
    "branch": "M9 42V29Q9 22 16 22H31Q39 22 39 14V6 M32 12l7-7 7 7 M9 30V6 M2 12l7-7 7 7",
    "code": "M14 13L3 24l11 11 M34 13l11 11-11 11 M29 6L19 42",
    "merge": "M11 14v20 M11 6a4 4 0 1 0 .01 0 M37 34a4 4 0 1 0 .01 0 M11 34a4 4 0 1 0 .01 0 M37 34v-8q0-8-8-8H19 M25 12l-6 6 6 6",
    "model": "M14 12l10-6 10 6 8 12-8 12-10 6-10-6-8-12z M14 12l20 24V12L14 36z M6 24h36 M24 6v36",
    "form": "M7 5h34v38H7z M13 15l3 3 5-6 M26 15h9 M13 25h22 M13 34h15",
    "chat": "M5 6h31v22H17L8 35v-7H5z M15 15h12 M23 34h8l8 7v-7h4V16",
    "window": "M4 7h40v34H4z M4 17h40 M10 12h1 M17 12h1 M12 24h24 M12 31h15",
    "chain": "M17 22l11-11a8 8 0 1 1 11 11l-7 7 M31 26L20 37A8 8 0 1 1 9 26l7-7 M17 31l14-14",
    "docs": "M13 4h20l8 8v25H13z M33 4v9h8 M6 12v32h27 M20 20h14 M20 28h11",
    "search": "M20 5a15 15 0 1 0 .01 0 M31 31l12 12 M13 17h14 M13 23h9",
    "quote": "M7 4h34v40H7z M15 13h18 M15 20h14 M16 28h4v4l-3 4 M27 28h4v4l-3 4",
    "rank": "M5 15h13 M5 25h22 M5 35h30 M36 25V6 M29 13l7-7 7 7",
    "parallel": "M4 24h8V10h29 M35 4l6 6-6 6 M12 24h29 M35 18l6 6-6 6 M12 24v14h29 M35 32l6 6-6 6",
    "team": "M24 5a6 6 0 1 0 .01 0 M13 40v-7a11 11 0 0 1 22 0v7z M10 13a5 5 0 1 0 .01 0 M38 13a5 5 0 1 0 .01 0 M8 29q-5 1-5 9h4 M40 29q5 1 5 9h-4",
    "loop": "M41 18a18 18 0 0 0-34-1 M41 8v10H31 M7 30a18 18 0 0 0 34 1 M7 40V30h10 M17 24l5 5 9-10",
    "graph": "M18 4h12v11H18z M4 33h12v11H4z M32 33h12v11H32z M24 15v9 M10 33v-9h28v9",
    "trace": "M4 8h40v32H4z M4 25h9l6-10 8 18 6-10h11",
    "plan": "M11 10H5v33h38V10h-6 M16 5h16v10H16z M13 24l3 3 6-6 M28 24h8 M13 34h23",
    "tool": "M42 13L32 23l-7-7L35 6A13 13 0 0 0 18 22L5 35l8 8 13-13A13 13 0 0 0 42 13z",
    "memory": "M10 10h28v28H10z M18 18h12v12H18z M17 4v6 M24 4v6 M31 4v6 M17 38v6 M24 38v6 M31 38v6 M4 17h6 M4 24h6 M4 31h6 M38 17h6 M38 24h6 M38 31h6",
    "plug": "M16 4v11 M32 4v11 M10 15h28v5a14 14 0 0 1-28 0z M24 34v10",
    "shield": "M24 4L6 11v9q0 16 18 24 18-8 18-24v-9z M15 23l6 6 12-13",
    "database": "M6 12a18 7 0 1 0 36 0 18 7 0 1 0-36 0 M6 12v24a18 7 0 0 0 36 0V12 M6 24a18 7 0 0 0 36 0",
    "server": "M5 6h38v14H5z M5 28h38v14H5z M12 13h1 M12 35h1 M24 13h12 M24 35h12",
    "stream": "M4 21v6 M12 15v18 M20 5v38 M28 13v22 M36 9v30 M44 19v10",
    "boxes": "M24 3l10 6-10 6-10-6z M14 9v12l10 6 10-6V9 M24 15v12 M4 27l10-6 10 6-10 6z M4 27v11l10 6 10-6V27 M14 33v11 M24 27l10-6 10 6-10 6z M24 38l10 6 10-6V27 M34 33v11",
    "cloud": "M13 36a10 10 0 0 1-2-20 14 14 0 0 1 27 2 9 9 0 0 1-2 18 M24 42V20 M16 28l8-8 8 8",
}


def icon(key):
    return (f'<svg aria-hidden="true" viewBox="0 0 48 48" fill="none" stroke="currentColor" '
            f'stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="{symbols[key]}"/></svg>')


def lesson(key):
    unit, no = key.split("/")
    path, = WEB.glob(f"*-mid/unit-{unit}/{no}-*.html")
    label = f"MP-{no[2:]}" if no.startswith("mp") else f"{unit.upper()}단원 {no}강"
    return f'<a href="{BASE}{path.relative_to(WEB)}" target="_blank" rel="noopener">{label} ↗</a>'


def clock(seconds):
    return f"{seconds//60:02}:{seconds%60:02}"


def jump(n, label, cls=""):
    return f'<a class="{cls}" href="#s{n+2}" aria-label="{n}주차 {escape(weeks[n-1]["title"])}">{label}</a>'


pages, options = [], []
elapsed = 0


def page(cls, title, body, note, seconds, links=""):
    global elapsed
    i = len(pages) + 1
    options.append(f'<option value="{i}">{escape(title)}</option>')
    pages.append(f'''<section class="{cls}" id="s{i}">
{body}
<aside hidden><b>{clock(elapsed)} – {clock(elapsed+seconds)}</b>{escape(note)}{links}</aside>
</section>''')
    elapsed += seconds


def header(label):
    return f'<header><span>{label}</span><span>한국경제신문 × 토스뱅크　 /　 LLM 개발자·엔지니어 과정</span></header>'


cover = '''<header>한국경제신문 × 토스뱅크</header>
<h1>LLM 개발자·엔지니어 과정<br>24주 학습 로드맵</h1>
<p>수업일 120일　 ·　 총 960시간　 ·　 소민호 강사</p>
<div class="route">''' + "".join(f'<div>{icon(k)}<strong>{t}</strong></div>' for k, t in [
    ('code','Python 기초'), ('model','언어 모델 활용'), ('search','문서 검색'), ('graph','AI 에이전트'), ('cloud','서비스 배포')
]) + '</div>'
page('cover', '개강 안내', cover, deck['opening'], 20)

overview = header('전체 일정') + '<h1>6개월의 수업과 두 번의 프로젝트</h1><div class="scale">'
rows = []
for idx, (a, b, label, summary) in enumerate(phases):
    overview += f'<i class="phase{idx}" style="flex:{b-a+1}"></i>'
    rows.append(f'<a href="#s{(a-1)//5+3}" class="phase{idx}"><b>{a}~{b}일차</b><strong>{label}</strong>'
                f'<span>{summary}</span><b>{8*(b-a+1)}시간</b></a>')
overview += '</div><div class="periods">' + ''.join(rows) + '</div><footer>수업일 5일을 한 주로 묶었습니다. 휴일에 따라 실제 달력 주차는 달라질 수 있습니다.</footer>'
page('overview', '전체 일정과 프로젝트', overview, deck['overview'], 40)

for w in weeks:
    n = w['week']
    start, end = 5*n-4, 5*n
    selected = [(idx, label) for idx, (a,b,label,_) in enumerate(phases) if a<=end and b>=start]
    label = ' → '.join(name for _, name in selected)
    body = header(f'{n:02}주차　 /　 {start}~{end}일차　 ·　 {label}')
    body += f'<h1>{escape(w["title"])}</h1><p>{escape(w["goal"])}</p><div class="map" aria-label="주차별 학습 순서">'
    assert len(w['topics']) == 3
    days = set()
    for i, topic in enumerate(w['topics']):
        bounds = [int(d) for d in topic['days'].split('~')]
        days.update(range(bounds[0], bounds[-1]+1))
        body += f'''<button class="topic" data-part="{i}" aria-pressed="false">
<span class="symbol">{icon(topic["icon"])}</span>
<small>{topic["days"]}일차</small><strong>{escape(topic["name"])}</strong>
<span class="description">{escape(topic["description"])}</span></button>'''
    assert days == set(range(start,end+1))
    body += '</div><footer class="ruler" aria-label="주차 선택">' + ''.join(
        jump(j, str(j), 'here' if j==n else '') for j in range(1,25)) + '</footer>'
    links = '<div class="lessons">관련 교재' + ''.join(lesson(key) for key in w['lessons']) + '</div>'
    page(f'week phase{selected[-1][0]}', f'{n}주 · {w["title"]}', body, w['notes'], 48, links)

index = header('질의응답') + '<h1>주차별 수업 내용과 프로젝트에 관한 질문</h1><div class="index">'
for w in weeks:
    n = w['week']
    index += jump(n, f'<b>{n:02}주</b><span>{escape(w["title"].replace("최종 프로젝트 · ", ""))}</span>')
page('closing', '질의응답 · 주차별 목차', index + '</div>', deck['closing'], 150)
assert 1200 <= elapsed <= 1500
guide_index = ''.join(jump(i, f'{i}주') for i in range(1,25))
template = (HERE / 'template.html').read_text()
for key, value in [('TITLE', escape(deck['title'])), ('PAGES', '\n'.join(pages)),
                   ('OPTIONS', '\n'.join(options)), ('WEEKS', guide_index), ('TOTAL', clock(elapsed))]:
    template = template.replace(f'@{key}@', value)
(WEB / 'roadmap.html').write_text(template)
print(f'{len(pages)} slides, {clock(elapsed)}')
