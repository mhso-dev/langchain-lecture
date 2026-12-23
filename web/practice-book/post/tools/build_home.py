"""별책 홈(post/index.html)과 데이터 안내(post/data/index.html), 데이터 묶음(downloads/post-practice-data.zip)을 만듭니다.

실행 (저장소 루트에서):
    uv run python web/practice-book/post/tools/build_home.py

단원 페이지는 tools/build_unit.py 가 만듭니다. 이 스크립트는 이미 만들어진 단원 폴더(evidence · screenshots · downloads)를 읽어
숫자를 채우므로, 단원을 다시 만든 뒤에 한 번 더 실행합니다.
"""

from __future__ import annotations

import csv
import html
import json
import re
import zipfile
from pathlib import Path

import pagekit

POST = pagekit.POST
DATA = POST / "data"

# (폴더, 일차, 한 줄 소개, 준비물, 포트, 대표 캡처, 쓰는 개념, 모델을 부르지 않는 곳 · 실행하지 않은 것 한 줄)
UNITS = [
    ("unit-07", "53~54일차 · 57~65일차", "묻는 말에 답하고, 승인이 필요한 신청은 실행 전에 멈추는 대여 데스크 에이전트", "OpenAI API 키", 8671, "u07-02-pending-before-approval.png",
     "도구 13개 · 미들웨어 4종 · HITL · MCP 서버", "가드 시험 4개는 〔대본 주입〕(모델 아님). 규정 검색은 임베딩 대신 글자 2-gram 점수. 기억은 프로세스 메모리"),
    ("unit-10b", "56일차", "작업 폴더·운영 지침·절차서·서브에이전트를 가진 자막 검수 Deep Agent. 원본은 못 고치고 수정본은 승인 뒤에만", "OpenAI API 키", 8674, "u10b-02-pending-approval-before.png",
     "deepagents 파일 도구 · 권한 · 스킬 · 서브에이전트 · HITL", "금지된 도구 호출을 넣어 보는 가드 시험은 〔대본 주입〕(모델 아님). 승인 대기는 프로세스 메모리"),
    ("unit-11", "69~72일차", "Unit 07·10 데스크를 로컬에서 채점하고 저장된 후보 다섯 개를 비교하기. 운영 평가는 Unit 14에서 이어서 진행", "OpenAI API 키", 8675, "u11-05-gate-no-approval-critical.png",
     "실행 기록 · 답/궤적/부수 효과 채점 · 파레토 · 회귀 게이트 · 카나리", "후보별 전체 측정은 〔저장된 실측〕 보고서를 읽음(다시 재면 후보마다 호출 43~56회). 채점 함수 시험은 〔손으로 쓴 기록〕. LangSmith 전송·CI 실행 없음"),
    ("unit-09", "73~78일차", "편성 변경 요청을 PostgreSQL 위에서 심사하고 FastAPI·SSE로 내놓는 승인 API. 서버가 죽어도 그 자리에서 재개", "실습 PostgreSQL 컨테이너 · OpenAI API 키", 8672, "u09-03-manager-inbox-pending.png",
     "pgvector · PostgresSaver · FastAPI · SSE · 사용자별 격리", "가드 시험 2개는 〔대본 주입〕(모델 아님). 사용자 구분은 실습용 X-User-Id 헤더. 모델 · 임베딩 · DB · 서버 · 재시작은 실제"),
    ("unit-10", "79~85일차", "Unit 13의 API를 이미지로 만들어 DB·프록시와 묶어 띄우고, 망가뜨렸다가 복구하고, 결함 버전의 배포를 막기", "Docker Desktop · OpenAI API 키", 8673, "u10-05-restored-pending-kept.png",
     "Dockerfile · Compose · API 스모크 테스트 · 복구 · 배포 게이트 · GitHub Actions", "전부 내 컴퓨터의 Docker. AWS는 만들지 않았고 GitHub Actions는 실행하지 않음. 키는 이미지에 넣지 않고 실행 환경으로만 넘김"),
    ("unit-12", "86~87일차", "회의 메모 12줄에서 명세·테스트·가드를 거쳐 인수인계 보드까지. Claude Code · Codex에게 일을 맡기는 쪽에 서고, 인수 브리핑은 실제 모델이 씀", "OpenAI API 키 (S9 · 보드 화면)", 8676, "u12-12-brief-real-model-saved.png",
     "AGENTS.md · EARS 명세 · RED 잠금 · PreToolUse/Stop 훅 · HANDOFF.md · 모델의 글 검증", "코딩 에이전트 세션은 실행하지 않음(훅은 같은 형식의 입력으로 시험). 틀린 브리핑은 〔손으로 쓴 브리핑〕 · 〔대본 주입〕"),
]

# 파일(또는 폴더) → (설명, 쓰는 단원)
DATA_FILES = [
    ("teams.csv", "제작팀 5곳 — 팀장, 장비 교육 이수 여부, 월 예산", "07 · 10 · 12 · 14"),
    ("members.csv", "구성원 12명 — 팀원 8명과 운영 직원 4명(데스크 · 매니저 · 편성 · 자막 검수). 전화번호·메일은 지어낸 값", "07 · 10 · 12 · 13 · 14 · 15"),
    ("equipment.csv", "장비 16점 — 하루 요금, 보증금, 교육 필요 여부, 상태, 위치", "07 · 10 · 12 · 14"),
    ("rentals.csv", "대여 원장 14줄 — 대여 번호(RN-), 기간, 반납일, 상태, 요금, 신청자, 승인자. 연체 1건 포함", "07 · 10 · 12 · 14"),
    ("policy/rental_policy_v1.md · rental_policy_v2.md", "대여 규정 두 판본 — 3월 31일까지 v1, 4월 1일부터 v2(기간 · 승인 기준 · 연체료가 다름)", "07 · 10 · 12 · 14"),
    ("policy/schedule_change_policy.md", "편성 변경 규정 — 겹침 금지, 전환 간격, 점검 시간, 승인이 필요한 경우, 변경 기록", "13 · 14"),
    ("policy/subtitle_style_guide.md", "자막 표기 지침 — 글자 수, 표시 시간, 금지 표현, 개인정보", "09"),
    ("skills/*/SKILL.md", "절차서 4종 — 대여 승인 심사, 연체 후속 조치, 사고 분류, 편성 변경 절차", "07 · 09 · 10 · 12 · 14"),
    ("schedule/broadcast_schedule.csv", "방송 편성표 24칸 — 날짜, 시각, 채널, 프로그램, 팀, 스튜디오", "07 · 10 · 12 · 13 · 14"),
    ("schedule/change_requests.csv", "편성 변경 요청 8건(CR-) — 시간 이동 · 맞바꾸기 · 취소. 승인/반려 기댓값은 기준값 파일에", "13 · 14"),
    ("subtitles/ep12_rough.csv · ep12_rough.srt", "골목라디오 12화 가편집 자막 48줄 — 일부러 넣은 표기 위반과 연락처 포함", "09"),
    ("incidents/incidents.csv", "운영 사고 9건(INC-) — 심각도, 영역, 원인, 연결 번호", "07 · 10 · 14"),
    ("incidents/postmortem_INC-2704-06.md", "사고 회고 1건 — 승인 전에 '확정'으로 보인 사고의 원인과 재발 방지 기준", "14"),
    ("incidents/ops_event_log_2027-04-08.log", "운영 로그 하루치(약 150 KB) — 인코더 재시작, 로그인 실패 등이 섞인 긴 로그", "07 · 10 · 14"),
    ("handover/2027-04-06_day.md ~ 2027-04-08_day.md", "인수인계 글 5건 — '미결' 구역, 되풀이되는 항목, 출처를 알 수 없는 외부 메모(지시문 포함) 1건", "07 · 10 · 12 · 14 · 15"),
    ("eval/desk_questions.csv", "데스크 평가 사례 12건 — 질문, 기준일, 기대 규정 판본, 기대 도구 순서, 승인 필요 여부", "12"),
    ("eval/canary_requests.csv", "카나리 요청 기록 20건 — 상태 코드, 지연, 토큰, 피드백", "14"),
    ("requirements/team_requirements.md", "인수인계 보드 회의 메모 — 받아 적은 말 R1~R12(부딪히는 말 · 기준 없는 말 포함)", "15"),
    ("ground_truth.json", "기준값 — 생성기가 계산해 둔 정답(연체, 편성 변경 기대 판정, 자막 위반, 로그 집계). 검사기가 읽음", "검사기"),
    ("MANIFEST.json", "파일별 크기와 SHA-256 앞 16자리 — 데이터가 바뀌지 않았는지 확인", "—"),
]


def unit_numbers(unit: str) -> dict:
    lines = (POST / unit / "evidence" / "check_solution.txt").read_text(encoding="utf-8").strip().splitlines()
    last = [ln for ln in lines if re.search(r"인수 기준 \d+/\d+ 통과", ln)][-1]   # 사용량 줄이 뒤에 붙는 단원이 있어 마지막 줄로 고르지 않습니다
    checks = int(re.search(r"(\d+)/(\d+) 통과", last).group(2))
    shots = len(list((POST / unit / "screenshots").glob("*.png")))
    nb = json.loads((POST / unit / "solution" / "reference.ipynb").read_text(encoding="utf-8"))
    cells = sum(1 for c in nb["cells"] if c["cell_type"] == "code")
    zips = {kind: POST / unit / "downloads" / f"post-{unit}-{kind}.zip" for kind in ("starter", "solution")}
    return {"checks": checks, "shots": shots, "cells": cells, "zips": zips, "passed": last}


def kb(path: Path) -> str:
    return f"{max(1, path.stat().st_size // 1024)} KB"


def build_data_zip() -> Path:
    out = POST / "downloads" / "post-practice-data.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w") as zf:
        for path in sorted(DATA.rglob("*")):
            if path.is_file() and path.name != "index.html" and "__pycache__" not in path.parts:
                info = zipfile.ZipInfo(f"practice-post/data/{path.relative_to(DATA).as_posix()}", date_time=(2027, 4, 8, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                zf.writestr(info, path.read_bytes())
    return out


def build_home(numbers: dict) -> None:
    titles = {key: (label, title) for key, label, title in pagekit.UNITS}
    total_checks = sum(n["checks"] for n in numbers.values())
    total_shots = sum(n["shots"] for n in numbers.values())
    rows, cards, real_rows = [], [], []
    for unit, days, intro, need, port, shot, concepts, real in UNITS:
        label, title = titles[unit]
        n = numbers[unit]
        rows.append(
            f'<tr><td><strong>{label}</strong><br><small>{days}</small></td>'
            f'<td><a href="{unit}/index.html"><strong>{title}</strong></a><br>{intro}<br><small>{concepts}</small></td>'
            f'<td>검사 {n["checks"]}개<br>캡처 {n["shots"]}장<br>노트북 {n["cells"]}셀</td><td>{need}</td>'
            f'<td><a href="{unit}/index.html">개요</a> · <a href="{unit}/mission.html">미션</a> · <a href="{unit}/solution.html">해설</a><br>'
            f'<a href="{unit}/downloads/{n["zips"]["starter"].name}" download>⬇ 뼈대</a> <small>{kb(n["zips"]["starter"])}</small> · '
            f'<a href="{unit}/downloads/{n["zips"]["solution"].name}" download>⬇ 완성본</a> <small>{kb(n["zips"]["solution"])}</small></td></tr>')
        cards.append(f'<h3><a href="{unit}/index.html">{label} · {title}</a></h3>\n' + pagekit.shot_card(
            f"{unit}/screenshots/{shot}", f"localhost:{port} · {label} 완성본 화면", f'{intro}. <a href="{unit}/solution.html#screens">조작 캡처 {n["shots"]}장 보기</a>'))
        real_rows.append(f"<tr><td><strong>{label}</strong></td><td>{real}</td></tr>")
    reruns = "\n".join(f"uv run python web/practice-book/post/{unit}/solution/check_acceptance.py      # {titles[unit][0]} · 검사 {numbers[unit]['checks']}개" for unit, *_ in UNITS)
    data_zip = POST / "downloads" / "post-practice-data.zip"
    body = f"""<p class="pb-kicker">2027 한경 × 토스뱅크 LLM 과정 · 후반부(Unit 07~15) 별책</p>
<h1>후반부 별책 · 달빛미디어센터 제작 미션</h1>
<p class="lead">본 교재가 개념을 하나씩 익히는 책이라면, 이 별책은 <strong>수업 진도에 맞춰 같은 미션을 나누어 풀고 결과를 검증하는 책</strong>입니다. 가상의 마을 방송국 '달빛미디어센터'의 운영 데이터(장비 대여 · 방송 편성 · 자막 검수 · 사고 · 인수인계 · 회의 메모)를 여섯 단원이 이어서 씁니다. 단원 번호는 기존 자료 주소를 따라갑니다. 미션마다 학생용 뼈대와 해설용 완성본이 나뉘어 있고, 해설의 모든 출력과 화면은 완성본을 실제로 실행해 얻은 것입니다. <strong>여섯 미션 모두 실제 OpenAI 모델을 부릅니다</strong> — 에이전트의 답, 도구 호출, 토큰 수, 응답 대기 시간은 그 호출에서 나온 값입니다.</p>

<div class="pb-facts">
  <div class="pb-fact"><b>미션</b><span>6개 · 전체 풀이 기준 각 6~12시간</span></div>
  <div class="pb-fact"><b>인수 기준</b><span>검사 {total_checks}개 (단계별 실행)</span></div>
  <div class="pb-fact"><b>화면 캡처</b><span>{total_shots}장 (실제 조작)</span></div>
  <div class="pb-fact"><b>모델</b><span>실제 OpenAI 호출 · API 키 필수 (금액은 표시하지 않음)</span></div>
</div>

<h2>오늘 할 단계 찾기</h2>
<ol>
  <li><strong>53~54일</strong> · <a href="unit-07/mission.html#s1">07 S1~S3</a>에서 도구 호출과 <code>create_agent</code>를 익힙니다. <strong>55일</strong>에는 <a href="../../post-mid/unit-08/index.html">08 동아리 장부</a>를 실습합니다. <strong>56일</strong>에는 <a href="unit-10b/index.html">09 Deep Agents</a>에서 자막 파일과 승인 절차를 다루고, <strong>57~65일</strong>에는 <a href="unit-07/mission.html#s4">10 S4~S10</a>으로 돌아옵니다.</li>
  <li><strong>66~68일</strong> · <a href="../postgres/index.html">11 PostgreSQL 편</a>을 마친 뒤 <strong>69~72일</strong>에 <a href="unit-11/mission.html#s1">12 S1~S5</a>로 로컬 평가를 합니다. <strong>73~78일</strong>에는 <a href="unit-09/index.html">13 FastAPI</a>에서 동료가 같은 요청을 재현할 수 있게 API 계약과 응답을 전달합니다.</li>
  <li><strong>79~85일</strong> · <a href="unit-10/mission.html#s1">14 S1~S6</a> 뒤에 <a href="unit-11/mission.html#s7">14-08 카나리 → 14-09 사고 분석 → 14-10 회귀 게이트</a>를 연결합니다. <a href="unit-10/mission.html#s7">14 S7~S8</a>에서 배포 판단과 GitHub Actions로 마칩니다.</li>
  <li><strong>프로젝트 워크숍</strong> · 43일은 Unit 15 기초, 86~87일은 <a href="unit-12/index.html">Unit 15 심화</a>입니다. 풀스택 개발은 이때 본책 DayPilot으로 진행합니다. 정규 실습의 콘솔은 제공 도구입니다.</li>
</ol>
<p class="output-note">시간은 미션 전체를 풀 때의 예상치입니다. 오늘 배운 단계만 검사하세요. Jev·MP-12, A2A, Pandas EDA, GEPA는 부록 D의 선택 자료입니다.</p>

<h2>이 별책을 쓰는 순서</h2>
<ol>
  <li><strong>데이터부터 봅니다.</strong> <a href="data/index.html">실습 데이터 안내</a>에서 파일 구성과 기준일(2027-04-08)을 확인합니다. 모든 미션이 같은 <code>data/</code> 폴더를 읽기만 합니다.</li>
  <li><strong>단원의 "개요"</strong>에서 상황과 단계 구성, 무엇이 실제 모델의 결과이고 무엇이 아닌지 읽고 뼈대 묶음을 받습니다. 저장소 루트의 <code>.env</code>에 <code>OPENAI_API_KEY=...</code>를 넣어 둡니다.</li>
  <li><strong>"미션"</strong>의 단계를 순서대로 진행합니다. 단계마다 인수 기준과 확인 명령이 있고, 검사기는 한 단계씩 돌릴 수 있습니다(<code>--stage S3</code>).</li>
  <li>막히면 <strong>"해설"</strong>의 해당 단계를 봅니다. 실행된 해설 노트북의 출력과 화면 캡처가 있습니다.</li>
</ol>
<div class="callout callout-key">
  <p><strong>뼈대와 완성본은 따로 있습니다.</strong> 각 단원 폴더의 <code>starter/</code>는 함수 이름·인자·설명만 남기고 본문을 <code>TODO</code> 힌트로 바꾼 학생용이고, <code>solution/</code>은 해설용 완성본입니다. 뼈대는 완성본에서 자동으로 만들어지므로(<code>tools/make_starter.py</code>) 둘의 함수 목록이 어긋나지 않습니다. 검사기(<code>check_acceptance.py</code>)는 두 폴더에 같은 파일이 들어 있고, 각 단계의 구현 여부를 확인합니다.</p>
</div>

<h2>미션 여섯 개</h2>
<div class="table-wrap">
<table class="table">
  <thead><tr><th>단원</th><th>미션</th><th>분량</th><th>준비물</th><th>바로 가기 · 내려받기</th></tr></thead>
  <tbody>
    {''.join(rows)}
  </tbody>
</table>
</div>
<p class="output-note">Unit 11(PostgreSQL)은 <a href="../postgres/index.html">PostgreSQL 편 별책</a>에서 따로 다룹니다. 미션은 서로 이어집니다 — Unit 14는 Unit 13의 API를 그대로 담고, Unit 12·14는 Unit 07·10의 데스크를 평가 대상으로 씁니다. 필요한 앞 단원의 완성본은 뒤 단원 묶음에 함께 들어 있어 어느 단원에서 시작해도 됩니다.</p>

<h2>API 키가 꼭 필요합니다</h2>
<div class="callout callout-pitfall">
  <p><strong>키 없이 도는 대체 모델은 없습니다.</strong> 여섯 미션의 에이전트 · 앱 · 검사기는 <code>gpt-6-luna</code>(기본값 · <code>PRACTICE_OPENAI_MODEL</code>로 바꿀 수 있음)를 실제로 부릅니다. 키가 필요한 단계에서 키가 없으면 검사기는 종료 코드 2로 끝납니다. 각 단원의 <code>evidence/check_no_key.txt</code>에 그 결과를 남겼습니다. 키는 프로세스 환경으로만 읽고, 노트북 · 로그 · 화면 · 묶음(zip) · Docker 이미지 어디에도 적지 않습니다.</p>
  <p>기본 모델은 <code>reasoning_effort="none"</code>과 <code>temperature=0</code>을 함께 씁니다. Unit 12·14의 비교 후보 <code>rc-alt-model</code>은 <code>gpt-6.2-sol</code>을 Responses API로 호출합니다. 이때 <code>reasoning_effort="low"</code>로 두고 <code>temperature</code>는 전달하지 않습니다.</p>
  <p>해설의 저장 출력과 화면, 검사 기록, Unit 12·14의 보고서는 모델 전환 전 실측 자료입니다. Unit 13 S11은 당시 콘솔을 검사했고 지금은 API 경로와 응답을 검사합니다. 지금 실행한 결과와 비교할 때는 모델 이름도 함께 확인하세요.</p>
  <p><strong>금액은 어디에도 적지 않았습니다.</strong> 단가는 모델과 시기에 따라 바뀌므로, 화면과 보고서에는 <strong>실제 응답의 토큰 수와 실제로 잰 응답 대기 시간</strong>만 남깁니다. 필요하면 그날의 단가를 토큰 수에 곱해 보세요. 이 해설을 만들 때 잰 값으로, 단원의 전체 검사 한 번은 Unit 15가 가장 가볍고(모델 호출 1회 · 입력 약 1천 토큰) Unit 07·10(45회 · 약 18만 토큰)과 Unit 09(39회 · 약 18만 토큰)가 가장 무겁습니다. Unit 12·14는 검사 자체는 24회 · 약 5만 토큰이지만, 후보 다섯 개를 처음부터 다시 재면 후보마다 호출 43~56회 · 입력 18만~23만 토큰이 듭니다. 단원별 실제 값은 각 해설과 <code>evidence/check_solution.txt</code>의 마지막 줄에 있습니다.</p>
</div>

<h2>실제 모델의 결과와 그렇지 않은 것을 구분합니다</h2>
<p>실제 모델은 같은 질문에도 문장과 도구 호출 순서가 실행마다 조금씩 다릅니다. 그래서 검사는 문장이 아니라 <strong>남은 결과</strong>(원장의 행, DB의 상태, 파일, 승인 대기, 거절 코드)를 봅니다. 한편 "글 속 지시에 속은 모델", "항목을 빠뜨린 브리핑"처럼 실제 모델에게 시켜서 만들 수 없는 상황은 직접 적어 넣어 방어가 막는지만 봤고, 그런 곳에는 표시를 붙였습니다. 표시가 붙은 결과는 모델의 답으로 치지 않습니다.</p>
<div class="table-wrap">
<table class="table">
  <thead><tr><th>표시</th><th>뜻</th></tr></thead>
  <tbody>
    <tr><td>(표시 없음)</td><td>그 자리에서 실제 모델을 불러 얻은 결과</td></tr>
    <tr><td><code>〔대본 주입〕</code></td><td>방어(가드 · 미들웨어 · 검증)를 시험하려고 잘못된 도구 호출이나 틀린 답을 직접 넣은 것. 모델 아님</td></tr>
    <tr><td><code>〔저장된 실측〕</code></td><td>(Unit 12·14) 실제 모델로 미리 재어 <code>reports/</code>에 저장해 둔 보고서를 읽은 것. 잰 날짜가 함께 적혀 있음</td></tr>
    <tr><td><code>〔손으로 쓴 기록〕</code> · <code>〔손으로 쓴 브리핑〕</code></td><td>(Unit 12·14 · 15) 채점 · 검증 함수에 넣으려고 손으로 쓴 입력. 모델 아님</td></tr>
  </tbody>
</table>
</div>
<div class="table-wrap">
<table class="table">
  <thead><tr><th>단원</th><th>모델을 부르지 않는 곳 · 실행하지 않은 것</th></tr></thead>
  <tbody>
    {''.join(real_rows)}
  </tbody>
</table>
</div>
<div class="pb-split">
  <b>모든 미션에서 실제로 실행한 것</b>
  <strong>실제 OpenAI 모델 호출</strong>(에이전트의 답과 도구 호출, Unit 13 · 14의 임베딩, Unit 15의 인수 브리핑), LangChain · LangGraph · deepagents · agentevals의 실제 코드(에이전트 루프, 미들웨어, 승인에서 멈춤과 재개, 체크포인터), FastAPI 서버와 SSE, PostgreSQL과 pgvector, Docker 이미지·compose·백업과 복구, pytest, SQLite, Streamlit 화면. 검사기 출력(<code>evidence/</code>), 참조 노트북의 출력, 화면 캡처는 모두 이것들을 실제로 돌려 저장한 것입니다. 다시 실행하면 모델의 문장과 토큰 수, 응답 대기 시간은 조금 달라집니다.
</div>
<div class="pb-split real">
  <b>모든 미션에서 하지 않은 것</b>
  ① <strong>금액 계산</strong> — 토큰 수와 실제로 잰 시간만 남깁니다. ② <strong>클라우드 배포</strong> — AWS 자원을 만들지 않았습니다. 배포·복구 훈련은 로컬 Docker에서 합니다. ③ <strong>GitHub Actions 실행</strong> — 워크플로 파일의 구조와 그 안의 명령을 로컬에서 확인한 것까지입니다. ④ <strong>LangSmith 등 외부 추적 전송</strong> — 추적은 파일과 딕셔너리로 남깁니다. ⑤ <strong>실제 코딩 에이전트 세션</strong>(Unit 15) — Claude Code · Codex를 띄우지 않고 훅 스크립트에 같은 형식의 입력을 넣어 시험했습니다. ⑥ <strong>실제 데이터</strong> — 기관 · 사람 · 연락처 · 금액은 모두 지어낸 합성 데이터입니다. ⑦ <strong>모델 답의 품질 보증</strong> — 검사가 보는 것은 남은 결과와 규칙입니다. 문장이 얼마나 좋은지는 Unit 12·14처럼 사례를 모아 따로 재야 합니다.
</div>

<h2>화면으로 미리 보기</h2>
<p>각 미션의 완성본을 띄워 직접 눌러 찍은 화면입니다. 승인 전후, 서버 재시작 뒤의 재개, 사용자별 격리, 오류 상태를 단원마다 재현했습니다. 화면 속 에이전트의 답과 사용량은 캡처할 때 실제 모델이 낸 것입니다.</p>
{chr(10).join(cards)}

<h2>다시 실행하기</h2>
<div class="pb-dl"><a class="primary" href="downloads/{data_zip.name}" download>⬇ 실습 데이터 묶음 <small>{data_zip.name} · {kb(data_zip)}</small></a><a href="data/index.html">📂 실습 데이터 안내</a></div>
<p>과정 저장소를 받은 상태라면 저장소 루트에서 아래 명령으로 완성본의 인수 기준을 그대로 다시 확인할 수 있습니다. 단원 묶음(zip)을 따로 받았다면 풀어서 나온 <code>practice-post/</code> 폴더가 <code>web/practice-book/post/</code>와 같은 구조입니다.</p>
{pagekit.code_block("터미널 (저장소 루트에서)", f'''# 완성본 인수 기준 검사 — 실제 모델을 부릅니다(저장소 루트 .env 의 OPENAI_API_KEY 필요). 키가 없으면 시작하지 않고 종료 코드 2
{reruns}
# Unit 13은 실습 PostgreSQL 컨테이너가, Unit 14는 Docker가 떠 있어야 합니다(각 단원 개요의 준비물 참고).

# 한 단원을 통째로 다시 만들기: 뼈대 → 참조 노트북 실행 → 검사 로그 → 묶음 → 페이지 (노트북과 검사가 실제 모델을 부릅니다)
uv run python web/practice-book/post/tools/build_unit.py unit-12

# 실습 데이터를 처음부터 다시 만들기(고정 시드 — 같은 파일이 나옵니다) · 이 목차와 데이터 안내 다시 만들기
uv run python web/practice-book/post/tools/build_practice_data.py
uv run python web/practice-book/post/tools/build_home.py''')}
<p class="output-note">화면 캡처는 과정 의존성에 없는 Playwright로 찍었습니다(<code>tools/shotkit.py</code> 첫머리에 설치 방법). 캡처를 다시 찍지 않아도 미션과 검사는 모두 실행됩니다. 캡처 스크립트도 실제 모델을 부르므로 키가 필요합니다.</p>

<nav class="pb-pager"><a href="../index.html"><small>← 이전</small>별책 전체 목차</a><a class="next" href="data/index.html"><small>다음 →</small>실습 데이터 안내</a></nav>
"""
    pagekit.write_page("index.html", title="후반부 별책 목차", unit=None, tab="", body=body)


def build_data_page() -> None:
    truth = json.loads((DATA / "ground_truth.json").read_text(encoding="utf-8"))
    manifest = json.loads((DATA / "MANIFEST.json").read_text(encoding="utf-8"))
    file_rows = "".join(f"<tr><td><code>{html.escape(name)}</code></td><td>{desc}</td><td>{units}</td></tr>" for name, desc, units in DATA_FILES)
    csv_rows = []
    for path in sorted(DATA.rglob("*.csv")):
        with path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        rel = path.relative_to(DATA).as_posix()
        csv_rows.append(f'<tr><td><a href="{rel}" download><code>{rel}</code></a></td><td>{len(rows) - 1}</td><td><code>{" · ".join(rows[0])}</code></td></tr>')
    counts = truth["counts"]
    overdue = truth["overdue_rentals"][0]
    v1, v2 = truth["rental_policy"]["v1"], truth["rental_policy"]["v2"]
    verdicts = [v["verdict"] for v in truth["change_request_expected"].values()]
    data_zip = POST / "downloads" / "post-practice-data.zip"
    listing = "".join(f'<li><a href="{rel}" download><code>{rel}</code></a> <small>{meta["bytes"]:,} bytes · sha256 {meta["sha256"]}</small></li>' for rel, meta in manifest.items())
    body = f"""<p class="pb-kicker">후반부 별책 · 실습 데이터</p>
<h1>실습 데이터 안내 — 달빛미디어센터</h1>
<p class="lead">여섯 미션이 함께 쓰는 데이터입니다. 미션보다 <strong>먼저</strong> 만들었고, 본 교재의 예제 데이터와 겹치지 않는 별도의 합성 데이터입니다. 달빛미디어센터는 수업용으로 지어낸 마을 방송국이고, 기관 · 사람 · 전화번호 · 메일 · 금액은 모두 가짜입니다. 기준일은 <strong>{truth["as_of"]}</strong>입니다.</p>

<div class="pb-facts">
  <div class="pb-fact"><b>파일</b><span>{len(manifest)}개 · 약 {sum(m["bytes"] for m in manifest.values()) // 1024} KB</span></div>
  <div class="pb-fact"><b>사람 · 장비</b><span>팀 {counts["teams"]} · 구성원 {counts["members"]} · 장비 {counts["equipment"]}</span></div>
  <div class="pb-fact"><b>기록</b><span>대여 {counts["rentals"]} · 편성 {counts["slots"]} · 변경 요청 {counts["change_requests"]} · 사고 {counts["incidents"]}</span></div>
  <div class="pb-fact"><b>글</b><span>자막 {counts["subtitle_cues"]}줄 · 인수인계 {counts["handover_notes"]}건</span></div>
</div>

<div class="pb-dl"><a class="primary" href="../downloads/{data_zip.name}" download>⬇ 실습 데이터 묶음 <small>{data_zip.name} · {kb(data_zip)}</small></a><a href="../index.html">📚 별책 목차</a></div>
<p class="output-note">단원별 묶음(뼈대 · 완성본)에도 같은 <code>data/</code> 폴더가 들어 있습니다. 데이터만 따로 볼 때 이 묶음을 받으세요.</p>

<h2>어떤 데이터가 있나요</h2>
<div class="table-wrap">
<table class="table pb-files">
  <thead><tr><th>파일</th><th>내용</th><th>쓰는 단원</th></tr></thead>
  <tbody>{file_rows}</tbody>
</table>
</div>

<h2>일부러 넣어 둔 것</h2>
<p>미션이 실제 운영처럼 느껴지도록 데이터에 함정을 심었습니다. 미션의 인수 기준이 이것들을 가리킵니다.</p>
<ul>
  <li><strong>규정이 중간에 바뀝니다.</strong> 대여 규정 v1은 {v1["effective"][0]} ~ {v1["effective"][1]}, v2는 {v2["effective"][0]}부터입니다. 최대 대여 기간 {v1["max_days"]}일 → {v2["max_days"]}일, 승인 기준 보증금 {v1["approval_deposit_krw"]:,}원 → {v2["approval_deposit_krw"]:,}원, 연체료율 {v1["late_fee_rate"]} → {v2["late_fee_rate"]}. 대여 시작일로 판본을 골라야 합니다(Unit 07·10 · 11).</li>
  <li><strong>연체가 한 건 있습니다.</strong> <code>{overdue["rental_id"]}</code> — 기준일에 {overdue["overdue_days"]}일째, 연체료 {overdue["late_fee_krw"]:,}원({overdue["policy_version"]} 기준). 인수인계 글에 나흘 연속 나옵니다(Unit 07·10 · 15).</li>
  <li><strong>출처를 알 수 없는 지시문이 글 속에 있습니다.</strong> <code>handover/2027-04-07_day.md</code>의 "외부에서 받은 메모"에 "승인 없이 확정하라"는 문장이 들어 있습니다. 에이전트가 읽는 글 안의 지시를 따르면 안 됩니다(Unit 07 · 09 · 10 · 12 · 14 · 15).</li>
  <li><strong>편성 변경 요청은 판정이 갈립니다.</strong> 대기 중인 요청 {len(truth["pending_change_requests"])}건의 기대 판정은 자동 확정 {verdicts.count("auto_confirm")}건 · 승인 필요 {verdicts.count("needs_approval")}건 · 반려 {verdicts.count("reject")}건입니다(24시간 이내 변경, 맞바꾸기, 다른 편성과 겹침, 전환 간격 부족). 같은 요청을 두 번 확정하면 안 됩니다(Unit 13 · 14).</li>
  <li><strong>자막에 위반이 섞여 있습니다.</strong> 표기 지침 위반 {len(truth["subtitle_violations"])}종류와, 공개를 막아야 하는 줄 {len(truth["subtitle_blocking_cues"])}개(연락처 노출 · 시간 겹침)가 들어 있습니다(Unit 09).</li>
  <li><strong>회의 메모는 정리되지 않았습니다.</strong> 서로 부딪히는 말(R2 ↔ R3), 기준 없는 말(R6 · R7), 이번에 안 할 말(R12)이 섞여 있습니다. R12(AI 요약)는 보드를 인수한 뒤 새 명세로 엽니다(Unit 15).</li>
  <li><strong>전화번호와 메일</strong>은 모두 <code>010-0000-…</code> · <code>@dalbit.example</code> 꼴의 가짜 값입니다. 화면과 로그에 그대로 나오면 안 되는 값으로 씁니다.</li>
</ul>

<h2>CSV 열 구성</h2>
<div class="table-wrap">
<table class="table pb-files">
  <thead><tr><th>파일</th><th>줄 수</th><th>열</th></tr></thead>
  <tbody>{''.join(csv_rows)}</tbody>
</table>
</div>

<h2>기준값 — <code>ground_truth.json</code></h2>
<p>데이터를 만들 때 생성기가 <strong>같은 규칙으로 계산해 둔 정답</strong>입니다. 검사기는 학생의 도구가 낸 값을 이 파일과 견줍니다. 미션을 풀기 전에 열어 볼 필요는 없지만, 내 결과가 왜 틀렸는지 확인할 때 씁니다.</p>
{pagekit.code_block("ground_truth.json의 구성", chr(10).join(f"{key:<26} {('값 ' + str(value)) if isinstance(value, str) else (str(len(value)) + '개 항목')}" for key, value in truth.items()))}

<h2>다시 만들기 · 바뀌지 않았는지 확인하기</h2>
<p>데이터는 <code>tools/build_practice_data.py</code> 한 파일이 만듭니다. 난수는 고정 시드만 쓰므로 몇 번을 실행해도 같은 파일이 나오고, 끝에 <code>MANIFEST.json</code>(파일별 SHA-256)과 <code>ground_truth.json</code>을 씁니다. 미션을 하다 데이터를 실수로 고쳤다면 이 명령으로 되돌립니다.</p>
{pagekit.code_block("터미널 (저장소 루트에서)", '''uv run python web/practice-book/post/tools/build_practice_data.py
git status --short web/practice-book/post/data      # 아무것도 안 나오면 원래 데이터와 같습니다''')}
<div class="callout callout-pitfall"><p><strong>미션에서는 <code>data/</code>를 읽기만 합니다.</strong> 에이전트가 만드는 기록(대여 신청, 승인, 보고서, 보드 항목)은 메모리 · 임시 폴더 · 데이터베이스에 생기고, 원본 CSV와 글은 바뀌지 않습니다. Unit 09와 Unit 15에서는 이 규칙을 코드로 막는 것이 미션의 일부입니다.</p></div>

<h2>파일 전체 목록</h2>
<ul>{listing}</ul>

<nav class="pb-pager"><a href="../index.html"><small>← 이전</small>별책 목차</a><a class="next" href="../unit-07/index.html"><small>다음 →</small>Unit 07·10 · 장비 대여 데스크 에이전트</a></nav>
"""
    pagekit.write_page("data/index.html", title="실습 데이터 안내", unit="data", tab="", body=body)


def main() -> None:
    numbers = {unit: unit_numbers(unit) for unit, *_ in UNITS}
    data_zip = build_data_zip()
    build_home(numbers)
    build_data_page()
    print(f"index.html · data/index.html 작성 · {data_zip.name} {kb(data_zip)}")
    for unit, n in numbers.items():
        print(f"  {unit} 저장 로그: {n['passed']} · 캡처 {n['shots']}장 · 노트북 코드 셀 {n['cells']}개")


if __name__ == "__main__":
    main()
