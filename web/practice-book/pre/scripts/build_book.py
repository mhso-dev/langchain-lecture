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
unit01_guide = '**첫날에는 두 결과를 따로 기록합니다.** 본 교재 01-01 강의 상단 카드에서 내려받은 학생용 01강 첫 코드 셀은 API 키 없이 `데이터 폴더 존재 여부: True`를 확인합니다. 커널이 준비되지 않았어도 간식비 1,199원 · 1,200원 · 1,201원 중 예산 1,200원을 **초과**하는 값과 **이상**인 값을 종이에 표시하세요. 이 별책의 시작 셀은 별도 CSV를 찾아 `데이터 준비: True`를 출력합니다.\n\n**공통 실습** · 11b까지 익힌 뒤 미션 1~4를 키 없이 실행합니다. 여기서 멈추세요. 미션 5는 Unit 02의 03강을 마친 뒤 실제 API로 실행합니다. 키를 나중에 등록한다면 저장 후 환경 변수를 설정한 터미널에서 Jupyter를 다시 열고 시작 셀부터 순서대로 실행하세요.\n\n**도전 실습** · 미션 2 뒤에 수량이 각각 "0"과 "1"인 서로 다른 접수 건을 만들어 clean_items에 전달하세요. 거절된 ID와 이유를 예상한 뒤 동료에게 설명하세요. 더 연습하려면 본 교재 부록 C-03에서 접수 기록 저장 방식을 교체해 보세요.'
for u in U:
    n=u['n']; cells=[nb.v4.new_markdown_cell(f"# Unit {n:02d} · {u['title']}\n\n{u['goal']}\n\n선수 범위: {u['scope']}\n\n예상 시간: {sum(m['minutes'] for m in u['missions'])}분 + 쉬는 시간. 각 코드 셀을 Shift+Enter로 하나씩 실행합니다. 모든 단원은 실제 OpenAI API 키가 필요합니다. 저장 출력은 새로 실행한 결과이며 재실행 시 달라질 수 있습니다. 생성 결과를 직접 읽고 검수하세요."),nb.v4.new_code_cell(setup),nb.v4.new_code_cell(f'from labs.unit{n:02d} import *')]
    student=[nb.v4.new_markdown_cell(f"# 학생 과제 · Unit {n:02d} · {u['title']}\n\n{u['goal']}\n\n이 파일은 미완성 과제입니다. NotImplementedError는 TODO를 채우기 전의 의도된 중단입니다. 전체 실행 대신 미션별로 작성하고 Shift+Enter로 확인하세요. `unit{n:02d}-solution.ipynb`는 막혔을 때 해당 미션만 비교합니다.\n\n{u['scope']}"),nb.v4.new_code_cell(setup),nb.v4.new_code_cell(f'from labs.unit{n:02d} import *')]
    if n == 1:
        for book_cells in (cells, student):
            book_cells[0].source = book_cells[0].source.replace("모든 단원은 실제 OpenAI API 키가 필요합니다. ", "") + "\n\n" + unit01_guide + '\n\n### 7일 공통 실습\n\n- 1일차 · 간식비가 예산과 같은 1,200원일 때 예산을 초과했는지 종이에 적고, 환경 확인은 따로 기록합니다.\n- 2일차 · 우산 한 건을 이름과 수량이 있는 딕셔너리로 만듭니다. 수량 "2"와 2의 자료형을 비교하세요.\n- 3일차 · 수량 목록 [2, 0, 1]에서 양수만 더합니다. 통과한 행 수와 수량 합계가 다른 이유를 설명하세요.\n- 4일차 · 숫자 문자열을 정수로 바꾸는 함수를 빈 셀에 쓰고 "많음"을 넣어 보세요. 예외로 중단된 줄을 찾고 처리합니다.\n- 5일차 · 11b까지 마치면 분실물 미션 1~4를 풀고 접수대 두 곳의 기록을 비교합니다.\n- 6일차 · 본 교재 12강 임시 저장소에서 브랜치 병합 전후의 설정값을 동료와 대조합니다.\n- 7일차 · 13강에서 충돌을 합의한 뒤 MP-01 정산기의 분담금 합계와 원금이 같은지 각자 한 사례씩 시연합니다.'
            book_cells[1].source = setup.replace("from labs.live import require_key\nrequire_key()\n", "")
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
