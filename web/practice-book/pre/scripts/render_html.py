from pathlib import Path
import json,html
import nbformat
ROOT=Path(__file__).resolve().parents[1]
U=json.loads((ROOT/'scripts/curriculum.json').read_text())
def e(x):return html.escape(str(x))
def shell(title,body):
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · 전반부 실습교재</title><link rel="stylesheet" href="assets/book.css"></head><body><header><a href="index.html">PRACTICE BOOK / 전반부</a><nav><a href="index.html#start">실행 안내</a><a href="index.html#data">데이터</a><a href="index.html#evidence">검증</a></nav></header><main>{body}</main><footer>Unit 01–06 · 합성 데이터 · 로컬 실습 · 모든 단원 실제 OpenAI API 키 필수입니다.</footer></body></html>'''
def code(x,cls=''):return f'<pre class="{cls}"><code>{e(x)}</code></pre>'
shots={2:[('unit02-reviewed.png','실제 생성한 LIVE 공지를 검수하고 화면을 전환한 뒤 기록을 확인했습니다.')],3:[('unit03-page.png','쪽별 분할 문맥을 실제 임베딩으로 검색하고 답변을 생성했습니다.'),('unit03-joined.png','연결 문맥 p.1,2로 실제 답변을 생성했습니다.')],4:[('unit04-reviews.png','실제 API의 안전·접근성·문구 검토를 읽었습니다.'),('unit04-clarify.png','실제 라우터가 만든 추가 질문을 확인했습니다.')],5:[('unit05-b-resumed.png','실제 생성 대본을 읽고 B를 재개했습니다. A는 대기 상태를 유지합니다.'),('unit05-final.png','A를 보류로 재개하고 B 상태 유지를 확인했습니다.')],6:[('unit06-baseline.png','실제 생성 및 Judge로 기준선을 평가했습니다.'),('unit06-candidate.png','같은 모델과 Judge에 날짜 필터를 적용한 후보를 평가했습니다.')] }
for u in U:
    n=u['n'];total=sum(m['minutes'] for m in u['missions'])
    notebook=nbformat.read(ROOT/f'notebooks/unit{n:02d}-solution.ipynb',as_version=4)
    executed=[c for c in notebook.cells if c.cell_type=='code'][2:]
    body=f'<div class="eyebrow">LAB {n:02d} / UNIT {n:02d}</div><h1>{e(u["title"])}</h1><p class="lead">{e(u["goal"])}</p><span class="pill">{total}분 + 쉬는 시간</span><span class="pill">5개 미션</span><p>{e(u["scope"])}</p>'
    body+=f'<div class="downloads"><a class="button" download href="notebooks/unit{n:02d}-student.ipynb">학생용 작성 노트북 .ipynb</a><a class="button secondary" download href="notebooks/unit{n:02d}-solution.ipynb">실행된 해설 노트북 .ipynb</a><a class="button secondary" href="downloads/pre-practice.zip" download>데이터 포함 전체 ZIP</a></div>'
    body+='<div class="callout"><strong>진행 방법</strong><p>전체 ZIP을 풀고 시작 셀부터 실행하세요. 학생용 작성 노트북의 TODO를 먼저 채웁니다. 각 미션은 예상 → 작성 → 한 셀 실행 → 출력 비교 → 관찰 기록 순서입니다. 과제의 NotImplementedError는 미완성 표시입니다. 막히면 아래 해설에서 해당 미션만 펼칩니다.</p></div>'
    body+='<div class="toc"><strong>오늘의 미션</strong><ol>'+''.join(f'<li><a href="#mission-{i}">{e(m["title"])}</a> · {m["minutes"]}분</li>' for i,m in enumerate(u['missions'],1))+'</ol></div>'
    body+='<h2>시작 셀</h2><p>데이터 경로를 찾고 이번 단원의 함수를 불러옵니다. 함수 본문은 페이지 아래 구현 원문과 labs 파일에 있습니다.</p>'+code([c for c in notebook.cells if c.cell_type=='code'][0].source+'\n'+f'from labs.unit{n:02d} import *')
    for i,(m,c) in enumerate(zip(u['missions'],executed),1):
        output=''.join(o.get('text','') if o.output_type=='stream' else o.get('data',{}).get('text/plain','') for o in c.outputs)
        body+=f'<section class="mission" id="mission-{i}"><div class="eyebrow">MISSION {i} / {m["minutes"]} MIN</div><h2>{e(m["title"])}</h2><p><strong>먼저 이해하기.</strong> {e(m["concept"])}</p><p><strong>할 일.</strong> {e(m["task"])}</p><div class="checkpoint"><strong>완료 기준</strong><p>{e(m["expected"])}</p></div><details><summary>해설 코드와 실제 저장 출력 확인</summary>{code(m["code"])}<p>실제 실행 출력</p>{code(output,"output")}<p><strong>출력 읽기.</strong> {e(m["expected"])}</p></details><div class="callout warning"><strong>회복 체크포인트</strong><p>{e(m["recovery"])}</p></div></section>'
        if n==3 and i==3:body+='<div class="flow" aria-label="쪽 경계 문맥 조립 흐름"><span>1쪽: 대상 + 확인 조건</span><b>＋</b><span>2쪽: 120분</span><b>→</b><span>같은 공지 문맥 + p.1,2</span></div>'
        if n==5 and i==3:body+='<div class="flow" aria-label="교차 재개 순서"><span>A 중단</span><b>→</b><span>B 중단</span><b>→</b><span>B만 재개</span><b>→</b><span>A 대기 불변 검사</span></div>'
    if u['app']:
        body+='<h2>Streamlit 앱으로 관찰하기</h2><p>압축을 푼 <code>pre</code> 폴더에서 실행합니다. 주소가 표시되면 브라우저로 여세요. 종료는 실행한 터미널에서 Ctrl+C입니다.</p>'+code(f'python -m streamlit run apps/{u["app"]}')
        body+=f'<p><a download href="apps/{u["app"]}">앱 소스 다운로드</a> · labs와 data도 필요하므로 처음에는 전체 ZIP을 받으세요.</p>'
        for filename,caption in shots[n]:
            body+=f'<figure><a href="evidence/{filename}"><img loading="lazy" src="evidence/{filename}" alt="{e(caption)}"></a><figcaption>{e(caption)} 앱은 동일 코드를 별도로 실호출한 화면으로 노트북과 문장이 달라질 수 있습니다. API 응답 ID/모델/usage는 evidence/api-calls.jsonl에 별도로 기록합니다.</figcaption></figure>'
    body+=f'<h2>제출할 결과</h2><ol><li>직접 작성한 노트북: 실행 순서와 관찰 기록을 보존합니다.</li><li>각 미션의 예상과 실제 출력이 달랐던 지점 한 가지, 원인과 수정 내용을 적습니다.</li><li>{"정상/거절 JSON 두 파일과 A/B 분리 결과" if n==1 else "앱에서 직접 바꾼 입력과 그 결과 화면"}을 첨부합니다.</li></ol>'
    body+=f'<details><summary>실제 구현 함수 전체 읽기 · labs/unit{n:02d}.py</summary><p>위 노트북과 앱이 함께 사용하는 구현입니다. 이 파일을 바꾸면 두 실행 경로 모두 다시 확인하세요.</p>{code((ROOT/f"labs/unit{n:02d}.py").read_text())}<a href="labs/unit{n:02d}.py" download>함수 소스 다운로드</a></details>'
    body+='<p><a href="labs/live.py" download>공유 실제 API 호출 함수 보기</a> · 키 유무 검사와 응답 메타데이터 기록을 포함합니다.</p>'
    body+='<nav><a href="index.html">전체 목차</a>'+ (f'<a href="unit{n+1:02d}.html">다음 단원 →</a>' if n<6 else '<a href="index.html#evidence">검증 범위 확인</a>')+'</nav>'
    (ROOT/f'unit{n:02d}.html').write_text(shell(u['title'],body),encoding='utf-8')
body='''<div class="eyebrow">HANDS-ON / PRE-MIDTERM</div><h1>직접 만들고,<br>실패를 읽고,<br>다시 실행하는 시간.</h1><p class="lead">분실물 접수대에서 팟캐스트 검수 흐름까지. Unit 01–06에서 배운 개념만으로 완성하는 30개의 단계별 미션입니다. 원문 데이터와 실행된 해설을 함께 내려받아 결과를 확인하세요.</p><span class="pill">6개 단원</span><span class="pill">30개 미션</span><span class="pill">총 1,130분 · 쉬는 시간 별도</span><span class="pill">Unit 01–06 모두 API 키 필수</span><div class="downloads"><a class="button" download href="downloads/pre-practice.zip">교재·데이터·코드 전체 다운로드</a><a class="button secondary" href="#start">처음 실행하기</a></div><div class="callout"><strong>학습 범위</strong><p>각 실습은 해당 단원의 표시된 강의를 배운 뒤 진행합니다. Unit 01은 Python과 제공 API 함수, Unit 02는 Pydantic과 Streamlit, Unit 03은 문서·분할·LCEL, Unit 04는 흐름·병렬 처리, Unit 05는 정적 중단·스레드, Unit 06은 평가를 사용합니다. 이 교재는 전체 본 교재를 대신하는 이론 요약이 아니라 충분한 시간을 들여 반복하는 별도 실습책입니다.</p></div><div class="grid">'''
for u in U:
    body+=f'<article class="card"><div class="num">0{u["n"]} / {sum(m["minutes"] for m in u["missions"])} MIN</div><h2>{e(u["title"])}</h2><p>{e(u["goal"])}</p><a href="unit{u["n"]:02d}.html">실습 시작 →</a></article>'
body+='''</div><h2 id="start">다운로드 후 다시 실행하기</h2><ol><li>전체 ZIP을 받아 폴더 구조 그대로 압축을 풉니다. 노트북 한 파일만 받으면 data/labs가 없어 실행할 수 없습니다.</li><li>Python 3.12를 준비하고 터미널에서 압축을 푼 <code>pre</code> 폴더로 이동합니다.</li><li>아래 명령으로 별도 가상환경과 라이브러리를 설치합니다. 검증 환경은 Python 3.12.15입니다.</li><li>Jupyter에서 학생용 작성 노트북을 열고 <strong>Python (pre-practice)</strong> 커널을 선택합니다. 미션마다 한 셀씩 실행합니다. 시작 전 OPENAI_API_KEY를 환경변수로 설정해야 합니다.</li></ol>'''
body+=code('python3.12 -m venv .venv\nsource .venv/bin/activate\npython -m pip install -r requirements.txt\npython -m ipykernel install --user --name pre-practice --display-name "Python (pre-practice)"\npython -m jupyter lab notebooks')
body+='<p>Windows PowerShell에서는 가상환경 생성에 <code>py -3.12 -m venv .venv</code>, 활성화에 <code>.venv\\Scripts\\Activate.ps1</code>을 사용합니다. Windows 및 새 환경 의존성 설치는 이번 검증에서 직접 실행하지 않았습니다. 설치가 막히면 수업에서 제공된 검증 환경을 사용하세요.</p><p><a href="requirements.txt" download>검증 버전 requirements.txt</a> · <a href="README.md">전체 실행 안내</a></p>'
body+='<h3>실행된 해설을 일괄 재검증</h3>'+code('python scripts/verify.py\npython scripts/render_html.py')+'<p>verify는 해설 6권을 새 커널에서 실행하고 저장 출력을 갱신합니다. render_html은 그 실제 출력을 웹 페이지에 반영합니다. 생성기 build_book은 노트북을 초기화하므로 학생이 작성 중인 파일에 실행하지 마세요.</p>'
body+='<h2 id="data">합성 데이터와 원문 파일</h2><p>기관·행사·실패 기록은 모두 합성입니다. 미디어센터 운영안내와 질문 CSV는 docs/practice-samples의 원본을 그대로 복사했습니다. 학교 연계 예외가 들어간 P-01 PDF는 원본과 분리한 새 합성 규정입니다.</p><div class="table-scroll"><table><thead><tr><th>파일</th><th>용도</th></tr></thead><tbody>'
for name,desc in [('lost-items.csv','Unit 01 · 정상과 네 가지 거절 사례'),('film-source.md','Unit 02 · 공지 원문'),('film-notices.json','Unit 02 · 정상/의미 반전/시각 누락 후보'),('배포용-운영안내.md','원본 운영안내 바이트 동일 사본'),('질문.csv','원본 Q1~Q6 질문'),('room-rules.json','원문 규정의 구조화 파생 데이터'),('page-boundary-ko.pdf','Unit 03 · 한글 2쪽 PDF, 조건/120분 경계'),('page-boundary-source.md','PDF 텍스트와 쪽 구분'),('festival-requests.json','Unit 04 · 공연/체험/재질문'),('podcast-episodes.json','Unit 05 · A/B 에피소드'),('golden.json','Unit 06 · dev/holdout 정답·근거'),('failure-traces.json','Unit 06 · 합성 실패 세 종류'),('provenance.json','원본 경로와 SHA-256'),('README.md','필드와 출처 설명')]:
    body+=f'<tr><td><a href="data/{name}" download>{e(name)}</a></td><td>{e(desc)}</td></tr>'
body+='</tbody></table></div><h2 id="evidence">실제 실행과 검증 범위</h2><p>모든 단원은 실제 OpenAI API를 호출합니다. Unit 01 인수인계, Unit 02 구조화 공지, Unit 03 임베딩 검색/답변, Unit 04 병렬 검토, Unit 05 대본, Unit 06 생성 및 LLM Judge를 사용합니다. 키 누락은 명확한 오류로 중단하고 모의 응답을 반환하지 않습니다.</p><p>API 호출에는 비용이 발생합니다. 기본 모델은 gpt-6-luna(추론 강도 none), 임베딩은 text-embedding-3-small입니다. OPENAI_MODEL로 생성 모델을, OPENAI_REASONING_EFFORT로 추론 강도를 바꿀 수 있으나 출력과 평가도 달라질 수 있습니다. Jupyter/Streamlit을 시작하기 전에 OPENAI_API_KEY를 환경에 설정하고 값은 출력하지 마세요.</p><p>사실 검수와 SHIP/HOLD 판정은 실제 모델 출력에 따라 달라집니다. 합성 F02 반례와 failure-traces.json은 진단 자료이며 API 응답으로 표시하지 않습니다. LangSmith 업로드, 운영 배포, Windows 및 새 환경 설치는 검증 대기입니다.</p><p><a href="evidence/verification.json">새 노트북 실행 결과</a> · <a href="evidence/api-calls.jsonl">실제 API 호출 메타데이터</a> · <a href="evidence/browser.json">브라우저 조작 기록</a> · <a href="evidence/REPORT.md">검증 보고서</a></p>'

(ROOT/'index.html').write_text(shell('직접 만들고 실패를 읽는 전반부 실습교재',body),encoding='utf-8')
print('HTML 7페이지 생성: 실행된 노트북 출력 사용')
