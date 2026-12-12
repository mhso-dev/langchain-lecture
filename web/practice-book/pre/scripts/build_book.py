"""미션 원본으로 학생/해설 노트북과 독립 HTML 교재 생성."""
from pathlib import Path
import json,html,ast
import nbformat as nb
ROOT=Path(__file__).resolve().parents[1]
U=json.loads((ROOT/'scripts/curriculum.json').read_text())
setup="""from pathlib import Path
import sys, json
candidates = [Path.cwd(), *Path.cwd().parents]
ROOT = next((p for p in candidates if (p/'data/lost-items.csv').exists()), None)
if ROOT is None:
    ROOT = next((p/'web/practice-book/pre' for p in candidates if (p/'web/practice-book/pre/data/lost-items.csv').exists()), None)
if ROOT is None:
    raise FileNotFoundError('압축을 모두 풀고 pre 폴더 또는 notebooks 폴더에서 시작하세요.')
sys.path.insert(0, str(ROOT))
DATA = ROOT/'data'
from labs.live import require_key
require_key()
print('데이터 준비:', (DATA/'lost-items.csv').exists())
"""
for u in U:
    n=u['n']; cells=[nb.v4.new_markdown_cell(f"# Unit {n:02d} · {u['title']}\n\n{u['goal']}\n\n선수 범위: {u['scope']}\n\n예상 시간: {sum(m['minutes'] for m in u['missions'])}분 + 쉬는 시간. 각 코드 셀을 Shift+Enter로 하나씩 실행합니다. 모든 단원은 실제 OpenAI API 키가 필요합니다. 저장 출력은 새로 실행한 결과이며 재실행 시 달라질 수 있습니다. 생성 결과를 직접 읽고 검수하세요."),nb.v4.new_code_cell(setup),nb.v4.new_code_cell(f'from labs.unit{n:02d} import *')]
    student=[nb.v4.new_markdown_cell(f"# 학생 과제 · Unit {n:02d} · {u['title']}\n\n{u['goal']}\n\n이 파일은 미완성 과제입니다. NotImplementedError는 TODO를 채우기 전의 의도된 중단입니다. 전체 실행 대신 미션별로 작성하고 Shift+Enter로 확인하세요. `unit{n:02d}-solution.ipynb`는 막혔을 때 해당 미션만 비교합니다.\n\n{u['scope']}"),nb.v4.new_code_cell(setup),nb.v4.new_code_cell(f'from labs.unit{n:02d} import *')]
    for i,m in enumerate(u['missions'],1):
        desc=f"## 미션 {i}. {m['title']} · {m['minutes']}분\n\n**먼저 이해하기**: {m['concept']}\n\n**할 일**: {m['task']}\n\n**완료 기준**: {m['expected']}\n\n**회복 체크포인트**: {m['recovery']}"
        cells.extend([nb.v4.new_markdown_cell(desc),nb.v4.new_code_cell(m['code']),nb.v4.new_markdown_cell('출력 읽기: '+m['expected'])])
        student.extend([nb.v4.new_markdown_cell(desc),nb.v4.new_code_cell(f'# 미션 {i}: 위 완료 기준을 만족하는 코드를 직접 작성하세요.\n# 필요한 함수의 본문은 ../labs/unit{n:02d}.py에서 확인합니다.\nraise NotImplementedError("미션 {i}을 작성한 뒤 이 줄을 지우세요.")'),nb.v4.new_markdown_cell('관찰 기록: 실행 전 예상 / 실제 출력 / 다른 이유 / 고친 부분을 여기에 적으세요.')])
    cells.append(nb.v4.new_markdown_cell('## 구현 함수 원문 읽기\n\n다음은 실제 호출한 함수의 소스입니다. 실행에 필요한 정의는 위에서 import했습니다. 함수의 조건과 반환값을 먼저 읽은 뒤 미션에서 입력값을 바꿔 보세요.'))
    source=(ROOT/f'labs/unit{n:02d}.py').read_text()
    for node in ast.parse(source).body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            cells.append(nb.v4.new_markdown_cell('```python\n'+ast.get_source_segment(source,node)+'\n```'))
    screenshots = {2: ['unit02-reviewed.png'], 3: ['unit03-page.png', 'unit03-joined.png'], 4: ['unit04-reviews.png', 'unit04-clarify.png'], 5: ['unit05-b-resumed.png', 'unit05-final.png'], 6: ['unit06-baseline.png', 'unit06-candidate.png']}
    if n in screenshots:
        cells.append(nb.v4.new_markdown_cell('## 실제 브라우저 조작 화면\n\n실제 로컬 Streamlit 앱의 입력·클릭 결과입니다. 핵심 생성 결과는 실제 OpenAI API 응답입니다. 앱은 동일 코드를 별도로 실호출하므로 노트북과 문장이 달라질 수 있습니다. 호출 메타데이터는 evidence/api-calls.jsonl에서 확인합니다. [전체 조작 기록](../evidence/browser.json)\n\n'+'\n\n'.join(f'![Unit {n:02d} 브라우저 확인 화면](../evidence/{name})' for name in screenshots[n])))
    for variant,content in [('solution',cells),('student',student)]:
        book=nb.v4.new_notebook(cells=content,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.12'}})
        nb.write(book,ROOT/f'notebooks/unit{n:02d}-{variant}.ipynb')
(ROOT/'scripts/curriculum.json').write_text(json.dumps(U,ensure_ascii=False,indent=2),encoding='utf-8')
print('학생 6권, 해설 6권 생성')
