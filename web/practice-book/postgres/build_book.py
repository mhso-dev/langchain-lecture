"""Build student/teacher notebooks from curriculum; never invent saved outputs."""
from pathlib import Path
import html, json, textwrap
import nbformat as nbf
from curriculum import MISSIONS
ROOT=Path(__file__).resolve().parent

def md(text): return nbf.v4.new_markdown_cell(text)
def code(text): return nbf.v4.new_code_cell(text)
def intro(day):
    return f'''# 공방 좌석예약 PostgreSQL · Day {day}\n\n**6개 미션 × 80분 = 8시간**. 먼저 `index.html`의 설치와 전용 DB 시작을 완료합니다. 셀마다 Shift+Enter를 누르고 바로 다음 출력 셀에서 결과를 확인합니다. 합성 데이터와 전용 PostgreSQL을 사용하며 **모든 미션에서 OpenAI API 키가 필수**입니다. 모델 호출은 유료이며 매번 실제 요청합니다. 운영 DB는 사용하지 않습니다.\n\n각 미션: 개념 10분 → 데이터 관찰 20분 → 구현 30분 → 동료 검산 10분 → 기록 10분. 쉬는 시간은 별도입니다. 답을 읽기 전 `starter/` 노트북에서 작업하세요. 이 노트북의 기본 쿼리는 초기 CSV 상태를 기준으로 합니다. `lab.py reset`은 전용 workshop 스키마만 초기화합니다.'''
SETUP='''from pathlib import Path
import sys, json
# Jupyter may start in postgres/, starter/ or answers/.
ROOT = Path.cwd().resolve()
if not (ROOT / "lab.py").exists():
    ROOT = ROOT.parent
assert (ROOT / "lab.py").exists(), "postgres 폴더 또는 바로 아래에서 실행하세요."
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from lab import connect, snapshot
from model_review import require_api_key, review_result, compare_claims
require_api_key()  # 환경변수가 없으면 숨김 입력; 키를 셀에 적거나 출력하지 않습니다.

def query(sql, params=None):
    with connect() as conn:
        cursor = conn.execute(sql, params)
        names = [column.name for column in cursor.description]
        return [dict(zip(names, row)) for row in cursor.fetchall()]
'''

def build():
    for day in [1,2,3]:
        solutions=[md(intro(day)+'\n\n이 파일은 **교사용 실행 해설**입니다.'),code(SETUP),code('print(snapshot())')]
        students=[md(intro(day)+'\n\n이 파일은 **학생 작업 공간**입니다. 정답 모듈을 불러오지 않습니다. SQL과 `starter/experiments.py`의 관찰 예제를 실행한 뒤 각 미션의 직접 작성·확장 과제를 해결하세요. 빈 함수부터 작성할 때는 `starter/exercise_skeletons.py`를 사용합니다. 저장 출력은 저자의 예제 실행이며 학생의 과제 완료를 뜻하지 않습니다.'),code(SETUP),code('print(snapshot())')]
        for m in [x for x in MISSIONS if x['day']==day]:
            description=f"## M{m['id']:02} · {m['title']}\n\n{m['concept']}\n\n### 작은 예제\n```{'sql' if 'sql' in m else 'python'}\n{m['example']}\n```\n\n### 미션\n{m['goal']}\n\n"+'\n'.join(f'{i+1}. {t}' for i,t in enumerate(m['tasks']))+f"\n\n**힌트:** {m['hint']}\n\n**검산:** {m['check']}\n\n**확장:** {m['extend']}"
            solutions.append(md(description));students.append(md(description))
            num=m['id']
            if 'sql' in m:
                solutions.append(code(f'sql_{num:02} = """\n{m["sql"]}\n"""\nresult_{num:02} = query(sql_{num:02})'))
                students.append(md('먼저 결과를 예측하고 아래 관찰 SQL을 실행합니다. 다음에는 미션의 조건·JOIN·집계를 직접 바꾸어 작성하고 다시 실행하세요.'))
                students.append(code(f'student_sql_{num:02} = """\n{m["sql"]}\n"""\nresult_{num:02} = query(student_sql_{num:02})'))
                (ROOT/'answers'/f'm{num:02}.sql').write_text('-- '+m['title']+'\n'+m['sql']+';\n')
                (ROOT/'starter'/f'm{num:02}.sql').write_text('-- '+m['title']+'\n-- '+m['goal']+'\n-- 검산: '+m['check']+'\n-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.\n'+m['sql']+';\n')
            else:
                fn=m['function']; prefix='await ' if fn=='pool_demo' else ''
                solutions.append(md(f'구현 원문은 `answers/experiments.py`의 `{fn}`입니다. 다음 셀에서 소스를 읽은 다음 실행합니다.'))
                solutions.append(code(f'import inspect\nfrom answers.experiments import {fn}\nprint(inspect.getsource({fn}))'))
                solutions.append(code(f'result_{num:02} = {prefix}{fn}()'))
                students.append(md(f'먼저 타임라인과 예상값을 적습니다. `starter/experiments.py`의 `{fn}` 소스를 읽고 실행한 뒤 확장 과제를 직접 구현하세요.'))
                students.append(code(f'import inspect\nfrom starter.experiments import {fn}\nprint(inspect.getsource({fn}))'))
                students.append(code(f'result_{num:02} = {prefix}{fn}()'))
            solutions.append(code(f'print(json.dumps(result_{num:02}, ensure_ascii=False, indent=2, default=str))'))
            solutions.append(md(f'**출력 읽기:** {m["check"]} 숫자뿐 아니라 반환 열 이름과 행의 의미를 확인합니다.\n\n**실패 시:** 연결 오류는 `lab.py status`로 확인합니다. 값이 예상과 다르면 작업 SQL을 저장한 뒤 전용 DB를 `lab.py reset`하고 해당 미션을 다시 실행합니다.'))
            solutions.append(code(f'_ = (ROOT / "outputs" / "m{num:02}.json").write_text(json.dumps(result_{num:02}, ensure_ascii=False, indent=2, default=str)+"\\n", encoding="utf-8")\n# 위 print 셀의 결과를 JSON 파일로 저장합니다.'))
            students.append(code(f'print(json.dumps(result_{num:02}, ensure_ascii=False, indent=2, default=str))'))
            students.append(code(f'(ROOT / "outputs" / "starter").mkdir(exist_ok=True)\n_ = (ROOT / "outputs" / "starter" / "m{num:02}.json").write_text(json.dumps(result_{num:02}, ensure_ascii=False, indent=2, default=str)+"\\n", encoding="utf-8")'))
            for track, cells in [('answers', solutions), ('starter', students)]:
                source_expr = (f'sql_{num:02}' if track == 'answers' else f'student_sql_{num:02}') if 'sql' in m else f'inspect.getsource({m["function"]})'
                cells.append(md('### 실제 API로 결과 해석하기\nSQL 출력부터 읽고 주장 하나를 예측하세요. 다음 셀은 실행 결과와 사람이 검토한 소스만 OpenAI에 보냅니다. API 오류는 실패 종류로 멈추며 저장된 답으로 대신하지 않습니다. 모델에는 DB 연결이나 SQL 실행 도구가 없습니다.'))
                cells.append(code(f'review_{num:02} = review_result({num}, result_{num:02}, {source_expr}, "{track}")'))
                cells.append(code(f'print(json.dumps(review_{num:02}["analysis"], ensure_ascii=False, indent=2))'))
                cells.append(md('**출력 읽기:** claims는 모델의 주장과 근거 값, reason은 SQL 의미·실패 사유, limitation은 관찰만으로 보장할 수 없는 점입니다. 그럴듯한 설명도 다음 셀의 원본과 대조하세요.'))
                cells.append(code(f'comparison_{num:02} = compare_claims(result_{num:02}, review_{num:02})\nprint(json.dumps(comparison_{num:02}, ensure_ascii=False, indent=2))'))
                cells.append(md(f'### 직접 대조하고 제출하기\n각 행의 sql_value와 model_value를 직접 비교하고 interpretation이 그 값으로 뒷받침되는지 판단하세요. value_matches는 문자·값 인용의 일치만 확인하며 해석의 정답 판정이 아닙니다.\n\n- M{num:02} 원본 열·행과 실제 값: **직접 작성**\n- 모델 주장 인용 / 동의·반박 / SQL 근거: **직접 작성**\n- {m["check"]} 기준과 모델 해석의 차이: **직접 작성**\n- 추가 SQL 또는 확장 실험으로 확인한 결과: **직접 작성**\n- API response_id와 사용 토큰은 outputs/{track}/m{num:02}-model.json에서 확인합니다. 키는 기록하지 않습니다.\n\n모델이 SQL을 제안해도 자동 실행하거나 그대로 붙여 실행하지 않습니다. 학생이 직접 검토·작성한 SQL만 query에 전달합니다.'))

        for kind,cells in [('answers',solutions),('starter',students)]:
            nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3 (workshop .venv)','language':'python','name':'python3'},'language_info':{'name':'python'}})
            nbf.write(nb,ROOT/kind/f'day{day}.ipynb')

if __name__=='__main__': build()
