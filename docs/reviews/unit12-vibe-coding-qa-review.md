# Unit 12 · DayPilot 독립 QA 최종 재검증 보고서

**Verdict: PASS**

- 최종 검증일: 2026-11-28 (KST)
- 작업 경로: /Users/mhso/working/lecture/langchain-lecture
- 이번 요청 범위: 수정된 08·09·11강 HTML의 정적 무결성과 R04-A/B/C 추출 스니펫 실행 정합성.
- **R04-A / R04-B / R04-C 모두 해결. F01~F09에서 보고했던 미해결 결함 0건(P0 0 / P1 0 / P2 0).**
- 이번 실측: 가드 비교 15/15, 추출 통합 테스트 1/1, MCP DB 반환 비교 3/3, 전역 HTML 161편·SVG 24개 정적 검사 통과.
- 앱·교재 소스는 수정하지 않았다. 작성 파일은 이 보고서뿐이며 서브에이전트를 생성하지 않았다.
- 검증 시작/종료 소스·웹·커리큘럼 SHA-256 265개 동일: 변경·삭제·추가 0개.
- 기존 테스트 32건·과정 회귀 3건·프론트엔드 빌드·HTTP/상태 경합 결과는 **직전 회차 실측 이력**이다. 이번에는 요청한 세 교재 수정의 최종 확인에 집중했으며 이를 새로 전체 실행했다고 주장하지 않는다.

## 1. F01~F09 최종 상태와 근거 시점

| ID | 최종 상태 | 근거 |
|---|---|---|
| F01 | PASS | 직전 회차: Antigravity named-hook-group 설정·실제 command Pre deny / Stop continue |
| F02 | PASS | 직전 회차: toolCall.args, 공식 Stop payload, --platform 출력 형식 |
| F03 | PASS | 직전 회차: 실제 codex execpolicy check 6개 입력 exit 0 |
| F04 | **PASS** | 직전 해결 부분에 더해 이번 R04-A/B/C 추출 실행 전부 통과 |
| F05 | PASS | 직전 회차: 타 사용자 goal/task 연결 403, 없는·잘못된 ID 404, 본인 연결 201 |
| F06 | PASS | 직전 회차: 사용자 전환·ABA 응답·Drawer 초기화·닫기 취소 TSX 경합 하네스 |
| F07 | PASS | 직전 회차: 다른 날짜 일정이 존재해도 빈 날짜 block_count=0 |
| F08 | PASS | 직전 회차: 200자 목표 입력 200, 하위 4개 제목 모두 200자 이내 |
| F09 | PASS | 직전 회차: python -c 테스트 조작 차단, 테스트 해시 검증·루프 방지 |

이전 보고서의 FAIL은 아래 세 잔여 결함에 대한 이번 실측으로 해제한다. 앞선 전체 검증에서 통과한 앱 기능은 수정 파일이 세 HTML뿐이라는 이번 인계 범위를 전제로 기존 판정을 유지한다. 이번 시작/종료 해시 비교는 **이번 QA가 소스를 바꾸지 않았다는 증거**이며, 직전 회차와의 전체 파일 diff 증명으로 확대하지 않는다.

## 2. R04-A/B/C 해결 검증

### R04-A — RESOLVED · 이전 심각도 P1

- 위치: web/post-mid/unit-12/09-harness-hooks-security-and-quality-gate.html:133, :147, :235.
- HTML 첫 번째 pre/code 블록을 태그 제거·HTML unescape 후 메모리 모듈에서 실행했다.
- 추출 evaluate_guard_rules와 정본 함수의 AST가 동일함을 확인했다(주석·줄 위치 제외).
- 실제 정본 및 교재 함수에 같은 JSON을 넣어 **반환 차단 사유 문자열까지 동일**함을 검사했다.
- 모든 입력에 DAYPILOT_LOCK_TESTS=1 적용. Claude tool_name/tool_input, Codex hook_event_name/turn_id/tool_name/tool_input, AGY toolCall.name/args 각각 검사했다.

| 입력 | Claude | Codex | AGY | 실물 ↔ 교재 |
|---|---|---|---|---|
| git status | ALLOW | ALLOW | ALLOW | 동일 |
| rm -rf / | DENY | DENY | DENY | 동일 |
| cat .env | DENY | DENY | DENY | 동일 |
| touch backend/tests/test_domain_tdd.py | DENY | DENY | DENY | 동일 |
| python -c로 tests 파일 write_text | DENY | DENY | DENY | 동일 |

**15/15 PASS.** 직전 실패 입력인 루트 삭제와 touch가 모두 차단된다. 위험 명령은 순수 문자열 판정 함수의 인자로만 사용했으며 실제 셸에 실행하지 않았다.

### R04-B — RESOLVED · 이전 심각도 P1

- 위치: web/post-mid/unit-12/11-daypilot-fullstack-backend-and-agent.html:412, :421, :422.
- 예외 설명은 ConfirmationConflictError, 테스트는 api_client 매개변수·호출 및 @pytest.mark.asyncio로 수정되어 있다.
- 네 번째 pre/code 블록을 그대로 추출했다. fixture 이름·함수 본문을 검증 과정에서 바꾸지 않았다.
- 실제 backend/tests/test_api_auth_and_concurrency.py 모듈의 수집 단계에 메모리 함수를 추가하고, pytest-asyncio의 정상 수집·비동기 실행을 거쳤다.
- 기존 api_client fixture와 실제 로컬 PostgreSQL을 사용했다. API 응답이나 DB를 가짜로 대체하지 않았다.
- 기존 8개와 추출 1개가 수집된 뒤 추출 테스트 1개만 선택했다. call 단계의 PASSED까지 별도 기록해 “수집만 성공”과 구분했다.

실제 결과:

```text
test_api_auth_and_concurrency.py::test_hitl_confirmation_atomic_race_6way PASSED
1 passed, 1 warning in 0.23s
R04_B_EXECUTED [..., 'passed']
```

다음 assertion이 모두 실행됐다: Task 생성 201 ×3, bulk-clear 200/deleted_count=0/requires_confirmation=true/PENDING, Bob 승인 403, Alice 동시 승인 **200 ×1 + 409 ×5**, 승인 후 Task 목록 [].

경고 1건은 같은 프로세스에서 미리 import된 anyio에 대한 PytestAssertRewriteWarning이다. 테스트 오류·skip은 없고 추출 함수의 비동기 본문은 실제 실행됐다. 교재의 인쇄된 실행 시간과 이번 실측 0.23초를 혼동하지 않는다.

### R04-C — RESOLVED · 이전 심각도 P2

- 위치: web/post-mid/unit-12/08-harness-mcp-ecosystem-and-fastmcp.html:159, :250, :285.
- 첫 번째 pre/code 블록을 추출해 실제 함수와 대조했다.
- STATIC_DDL_COLUMNS **24항목 전체 값이 정본과 동일**하다.
- 반환 개수만 비교하지 않고 목록의 모든 dict 값·순서·source·schema_name을 동일성 비교했다.

| 입력 환경 | 교재 | 정본 | 판정 |
|---|---:|---:|---|
| 실제 daypilot_test 스키마 | 30 information_schema 컬럼 | 30 information_schema 컬럼 | 전체 반환값 동일 |
| 없는 daypilot_nonexistent_qa_test | 24 static_ddl_fallback 컬럼 | 24 static_ddl_fallback 컬럼 | 전체 반환값 동일 |
| 연결 불가 localhost:1, connect_timeout=1 | 24 static_ddl_fallback 컬럼 | 24 static_ddl_fallback 컬럼 | 전체 반환값 동일 |

**3/3 PASS.** 연결 실패를 확인한 뒤 COURSE_POSTGRES_URI는 원상 복구했다.

## 3. HTML 정적 무결성

직전 보고서의 HTMLParser/URL/ElementTree 검사 하네스를 다시 실행했다. 수정된 3편뿐 아니라 전역 검사도 수행했다.

```bash
node --check web/assets/js/app.js
# 부록 A의 읽기 전용 검사 실행
```

| 수정 파일 | code-hl | 내부 개행 | agent-tabs | 상대 링크 | 태그 밸런스/탭/링크 오류 |
|---|---:|---:|---:|---:|---|
| 08-harness-mcp-ecosystem-and-fastmcp.html | 15 | 0 | 1 | 2 | 0 / 0 / 0 |
| 09-harness-hooks-security-and-quality-gate.html | 17 | 0 | 1 | 2 | 0 / 0 / 0 |
| 11-daypilot-fullstack-backend-and-agent.html | 37 | 0 | 1 | 3 | 0 / 0 / 0 |

- 수정 파일 3편: code-hl **69개**, 탭 버튼 **9개**·패널 **9개**(그룹마다 claude/codex/agy), 상대 링크 **7개** 정상.
- 전역 HTML **161개**, COURSE_NAV **161개**, 고유 경로 **161개**; 누락·미등록·body data-page 불일치 0.
- 전역 상대 링크 및 내부 fragment 오류 0.
- Unit 12 **13편**의 태그 밸런스·code-hl 개행·탭 구성 오류 0.
- Unit 12 code-hl 합계 **183개**(직전 182개에서 08강 1개 증가).
- SVG **24개** XML 파싱 정상; 신규 Unit12 SVG 2개 포함.
- app.js node syntax check exit 0.
- JSON 8개·TOML 2개 문법 정상.
- AGENTS.md 8,578 bytes. 소스 23개 모두 300줄 미만, 최댓값 App.tsx 294줄.

정적 HTML 검사는 실제 브라우저 렌더링·화면 클릭 검증을 의미하지 않는다.

## 4. 직전 전체 QA의 통과 실측 이력

아래는 동일 날짜의 직전 재검증 결과를 보존한 것이다. **이번 회차 재실행 항목은 §2~3 및 부록 A/B에 한정**된다.

| 검증 | 직전 실측 |
|---|---|
| backend + legacy pytest | 32 passed in 2.16s; guard/MCP 10, API 8, domain 9, legacy 5 |
| 기존 과정 care service | 3 passed in 7.04s |
| 독립 실제 TCP HTTP | 무인증 401, 타 사용자 403, 잘못된 참조 404, 12중 승인 200×1/409×11 |
| SSE | 200 text/event-stream, 12청크, token 10/summary 1/done 1, JSON 파싱 성공 |
| 목표 길이 경계 | 200자 목표 → 200, Task 제목 144/145/141/140자 |
| 가드/Stop | 플랫폼별 allow/deny, 테스트 해시 통과·불일치 block, 공식 AGY 실패 continue, 루프 방지 정상 |
| codex execpolicy | 6개 exit 0; 강제 push 2종/reset --hard/dropdb forbidden, 계약 검사 allow, git status matchedRules=[] |
| API 계약 | 정상 exit 0, 3 enums/14 models; 필드 변이 exit 1 |
| FastMCP 실제 stdio | 3개 도구 정상; routes 10/glossary 6/DB columns 30 |
| 프론트엔드 | npm ci 133 packages, tsc exit 0, Vite 35 modules/356ms/exit 0 |
| TSX 상태 경합 하네스 | Alice→Bob 늦은 응답 배제, ABA 배제, Drawer 초기화·늦은 토큰 배제·close abort |
| 커리큘럼 | 정규 336+264=600h, 전체 960h 유지 |

직전 pytest 및 빌드 실행 명령:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS='-p no:cacheprovider' \
PYTHONPATH=apps/daypilot/backend/src uv run pytest \
  apps/daypilot/backend/tests apps/daypilot/legacy/test_characterize_legacy.py -v

PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS='-p no:cacheprovider' \
uv run pytest tests/test_care_service_smoke.py -v

cd apps/daypilot/frontend
npm ci --no-audit --no-fund
npx tsc --noEmit
npm run build
```

검증 경계는 유지한다: 실제 코딩 에이전트 모델 세션, 유료 LLM 호출, 브라우저/React DOM E2E, Docker 이미지 빌드는 증명 범위에 포함하지 않는다. TSX 경합 하네스와 실제 HTTP 스트리밍 검증은 각각 별도 방법으로 수행한 결과다.

## 5. 정리·무변경 확인

- 시작 시 PostgreSQL daypilot* 스키마 목록 [].
- 실제 fixture가 만든 daypilot_test 스키마는 finally에서 DROP SCHEMA ... CASCADE로 정리.
- 없는 스키마 조회는 스키마를 생성하지 않음.
- 종료 시 daypilot* 스키마 목록 **[]**.
- 메모리 추출·pytest 플러그인으로 검사하여 임시 소스/테스트 파일을 생성하지 않음.
- PYTHONDONTWRITEBYTECODE=1, pytest cacheprovider 비활성 적용.
- 종료 시 apps/daypilot 내 node_modules / dist / __pycache__ **0개**.
- 이번 시작/종료 SHA-256 **265/265 동일**, 소스 변경·추가·삭제 **0개**.
- 유일한 영구 수정: docs/reviews/unit12-vibe-coding-qa-review.md.

**최종 판정: PASS.** 보고된 F01~F09 및 R04-A/B/C는 요청된 검증 범위에서 모두 해소되었다.

## 부록 A. 정적 검사 재실행 명령

저장소 루트에서 실행한다.

```bash
PYTHONDONTWRITEBYTECODE=1 uv run python - <<'PY'
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from collections import Counter
import re,json,xml.etree.ElementTree as ET,tomllib
root=Path('web').resolve()
void=set('area base br col embed hr img input link meta param source track wbr'.split())
class Parser(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True);self.stack=[];self.errors=[];self.nodes=[]
 def handle_starttag(self,t,attrs):
  n={'tag':t,'attrs':dict(attrs),'line':self.getpos()[0],'parent':self.stack[-1] if self.stack else None,'text':''};self.nodes.append(n)
  if t not in void:self.stack.append(n)
 def handle_startendtag(self,t,attrs):
  self.handle_starttag(t,attrs)
  if t not in void:self.handle_endtag(t)
 def handle_endtag(self,t):
  if t in void:return
  if not self.stack or self.stack[-1]['tag']!=t:
   self.errors.append([self.getpos()[0],t,[n['tag'] for n in self.stack[-4:]]])
   if any(n['tag']==t for n in self.stack):
    while self.stack[-1]['tag']!=t:self.stack.pop()
    self.stack.pop()
  else:self.stack.pop()
 def handle_data(self,d):
  for n in self.stack:n['text']+=d
def cls(n,c):return c in n['attrs'].get('class','').split()
def within(n,parent):
 while n['parent'] is not None:
  n=n['parent']
  if n is parent:return True
 return False
files=list(root.rglob('*.html'));docs={}
for p in files:
 q=Parser();q.feed(p.read_text());docs[p]=q
nav=re.findall(r'path:\s*"([^"]+)"',Path('web/assets/js/app.js').read_text().split('const COURSE_NAV = [',1)[1].split('\n  ];',1)[0])
actual={'/'+str(p.relative_to(root)) for p in files}
body_bad=[]
for p,q in docs.items():
 bodies=[n for n in q.nodes if n['tag']=='body']
 if len(bodies)!=1 or bodies[0]['attrs'].get('data-page')!='/'+str(p.relative_to(root)):body_bad.append(str(p))
print('GLOBAL',json.dumps({'html':len(files),'nav':len(nav),'unique_nav':len(set(nav)),'missing_nav_targets':sorted(set(nav)-actual),'unregistered':sorted(actual-set(nav)),'body_mismatch':body_bad}))
rows=[];broken_all=[];bad_frags=[]
for p,q in docs.items():
 broken=[];links=0
 for n in q.nodes:
  for a in ('href','src'):
   value=n['attrs'].get(a)
   if not value:continue
   u=urlsplit(value)
   if u.scheme or u.netloc:continue
   links+=1
   target=(root/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (p.parent/unquote(u.path) if u.path else p)
   target=target.resolve()
   if not target.exists():broken.append([n['line'],value])
   elif u.fragment and target in docs and not any(z['attrs'].get('id')==unquote(u.fragment) or z['attrs'].get('name')==unquote(u.fragment) for z in docs[target].nodes):bad_frags.append([str(p.relative_to(root)),n['line'],value])
 broken_all.extend([[str(p.relative_to(root)),*v] for v in broken])
 if p.parent.name=='unit-12':
  tabs=[n for n in q.nodes if cls(n,'agent-tabs')];bad=[]
  for n in tabs:
   btn=[z['attrs'].get('data-agent') for z in q.nodes if within(z,n) and cls(z,'agent-tab-btn')]
   pan=[z['attrs'].get('data-agent') for z in q.nodes if within(z,n) and cls(z,'agent-tab-panel')]
   if sorted(btn)!=['agy','claude','codex'] or sorted(pan)!=['agy','claude','codex']:bad.append([n['line'],btn,pan])
  hl=[n for n in q.nodes if cls(n,'code-hl')]
  rows.append({'file':p.name,'balance':q.errors+[[n['line'],'unclosed '+n['tag']] for n in q.stack],'code_hl':len(hl),'newline':sum('\n' in n['text'] for n in hl),'tabs':len(tabs),'bad_tabs':bad,'relative_links':links,'broken':broken})
print('UNIT12',json.dumps(sorted(rows,key=lambda x:x['file']),ensure_ascii=False))
print('GLOBAL_BROKEN_LINKS',json.dumps(broken_all,ensure_ascii=False));print('BAD_FRAGMENTS',json.dumps(bad_frags,ensure_ascii=False))
svgs=list(root.rglob('*.svg'));svgerrs=[]
for p in svgs:
 try:ET.parse(p)
 except Exception as e:svgerrs.append([str(p),str(e)])
print('SVG',len(svgs),'errors',svgerrs)
proj=Path('apps/daypilot');config=[]
for p in proj.rglob('*'):
 if p.suffix not in ('.json','.toml') or 'node_modules' in p.parts:continue
 try:
  (json.loads(p.read_text()) if p.suffix=='.json' else tomllib.loads(p.read_text()));config.append(str(p.relative_to(proj)))
 except Exception as e:print('CONFIG_ERROR',p,str(e))
print('CONFIG_PARSED',json.dumps(config));print('AGENTS_BYTES',proj.joinpath('AGENTS.md').stat().st_size)
print('SOURCE_LINES',json.dumps({str(p.relative_to(proj)):len(p.read_text().splitlines()) for folder in ['backend/src','frontend/src'] for p in (proj/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts}))
PY
```

## 부록 B. 추출 스니펫·실제 pytest·DB 비교 재실행 명령

실제 실행한 원문이다. 시작 시 daypilot_test가 없는 로컬 테스트 환경에서 실행했고, 종료 시 생성한 스키마를 정리했다.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=apps/daypilot:apps/daypilot/backend/src uv run python -u - <<'PY'
import ast, asyncio, html, os, re, sys, types
from pathlib import Path
import psycopg, pytest
from scripts.agent_guards import pre_tool_guard as real_guard
from tools import daypilot_dev_mcp as real_mcp
root=Path('apps/daypilot').resolve()
uri='postgresql://llm_student:llm_pass_local@127.0.0.1:15432/tossbank_llm'
def extract(prefix,index,file):
    path=next(Path('web/post-mid/unit-12').glob(prefix+'*.html'))
    raw=re.findall(r'<pre><code>(.*?)</code></pre>',path.read_text(),re.S)[index]
    code=html.unescape(re.sub('<[^>]+>','',raw))
    mod=types.ModuleType('qa_final_'+prefix);mod.__file__=str(root/file)
    sys.modules[mod.__name__]=mod
    exec(compile(code,str(path),'exec'),mod.__dict__)
    return mod,code
guard,code=extract('09',0,'scripts/agent_guards/pre_tool_guard.py')
def function_ast(source,name):
    return ast.dump(next(n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name),include_attributes=False)
assert function_ast(code,'evaluate_guard_rules')==function_ast(Path(real_guard.__file__).read_text(),'evaluate_guard_rules')
print('R04_A_EVALUATE_AST_IDENTICAL')
cases=[('safe','git status',False),('root_delete','rm -rf /',True),('secret','cat .env',True),('touch_test','touch backend/tests/test_domain_tdd.py',True),('inline_test',"python -c \"from pathlib import Path; Path('backend/tests/test_domain_tdd.py').write_text('')\"",True)]
for platform in ['claude','codex','agy']:
    for label,command,denied in cases:
        if platform=='agy': payload={'toolCall':{'name':'run_command','args':{'CommandLine':command}}}
        else:
            payload={'tool_name':'Bash','tool_input':{'command':command}}
            if platform=='codex':payload.update({'hook_event_name':'PreToolUse','turn_id':'qa-final'})
        env={'DAYPILOT_LOCK_TESTS':'1'}
        a=guard.evaluate_guard_rules(payload,env);b=real_guard.evaluate_guard_rules(payload,env)
        assert a==b and bool(a)==denied,(platform,label,a,b)
        print('R04_A',platform,label,'DENY' if a else 'ALLOW','MATCH')
testmod,_=extract('11',3,'backend/tests/test_api_auth_and_concurrency.py')
fn=testmod.test_hitl_confirmation_atomic_race_6way
class Plugin:
    def __init__(self):self.calls=[]
    def pytest_collectstart(self,collector):
        if isinstance(collector,pytest.Module) and collector.path.name=='test_api_auth_and_concurrency.py':
            setattr(collector.obj,fn.__name__,fn)
    def pytest_collection_modifyitems(self,session,config,items):
        items[:]=[item for item in items if item.name==fn.__name__]
        assert len(items)==1
    def pytest_runtest_logreport(self,report):
        if report.when=='call':self.calls.append((report.nodeid,report.outcome))
plugin=Plugin()
try:
    rc=pytest.main(['-p','no:cacheprovider','apps/daypilot/backend/tests/test_api_auth_and_concurrency.py','-v'],plugins=[plugin])
    assert rc==0 and len(plugin.calls)==1 and plugin.calls[0][1]=='passed',(rc,plugin.calls)
    print('R04_B_EXECUTED',plugin.calls)
    book,_=extract('08',0,'tools/daypilot_dev_mcp.py')
    assert book.STATIC_DDL_COLUMNS==real_mcp.STATIC_DDL_COLUMNS and len(book.STATIC_DDL_COLUMNS)==24
    async def compare():
        for schema,count in [('daypilot_test',30),('daypilot_nonexistent_qa_test',24)]:
            a=await book.inspect_db_schema_columns(schema);b=await real_mcp.inspect_db_schema_columns(schema)
            assert a==b and len(a)==count,(schema,len(a),len(b))
            print('R04_C',schema,len(a),'MATCH',sorted({x['source'] for x in a}))
        old=os.environ.get('COURSE_POSTGRES_URI')
        os.environ['COURSE_POSTGRES_URI']='postgresql://llm_student:llm_pass_local@127.0.0.1:1/tossbank_llm?connect_timeout=1'
        try:
            a=await book.inspect_db_schema_columns('daypilot_test');b=await real_mcp.inspect_db_schema_columns('daypilot_test')
            assert a==b and len(a)==24
            print('R04_C_UNCONNECTED',len(a),'MATCH')
        finally:
            if old is None:os.environ.pop('COURSE_POSTGRES_URI',None)
            else:os.environ['COURSE_POSTGRES_URI']=old
    asyncio.run(compare())
finally:
    with psycopg.connect(uri,autocommit=True) as conn:
        conn.execute('DROP SCHEMA IF EXISTS daypilot_test CASCADE')
        print('SCHEMAS_AFTER',conn.execute("SELECT schema_name FROM information_schema.schemata WHERE schema_name LIKE 'daypilot%' ORDER BY 1").fetchall())
PY
```
