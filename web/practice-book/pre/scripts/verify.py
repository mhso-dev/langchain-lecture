"""해설 6권을 실제 API로 새 실행. 키는 상위 프로세스에서 전달한다."""
from pathlib import Path
import os,sys,json,hashlib,platform,importlib.metadata as md,tempfile
import nbformat
from nbclient import NotebookClient
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ['LANGSMITH_TRACING']='false';os.environ['LANGCHAIN_TRACING_V2']='false'

def main():
    from labs.live import require_key
    require_key()
    report={'python':platform.python_version(),'packages':{},'notebooks':[],'checks':{},'mode':'live OpenAI API; no fallback'}
    audit=ROOT/'evidence/api-calls.jsonl'
    start=len(audit.read_text().splitlines()) if audit.exists() else 0
    for name in ['openai','streamlit','pydantic','langchain-core','langchain-text-splitters','langgraph','pypdf','nbclient','nbformat','reportlab']:
        report['packages'][name]=md.version(name)
    with tempfile.TemporaryDirectory(prefix='practice-kernel-',dir=ROOT) as temp:
        path=Path(temp)/'kernels/practice-pre';path.mkdir(parents=True)
        (path/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'Practice verification','language':'python'}))
        old=os.environ.get('JUPYTER_PATH','');os.environ['JUPYTER_PATH']=temp+(os.pathsep+old if old else '')
        for n in range(1,7):
            path=ROOT/f'notebooks/unit{n:02d}-solution.ipynb';notebook=nbformat.read(path,as_version=4)
            failure=None
            try:NotebookClient(notebook,timeout=180,kernel_name='practice-pre',resources={'metadata':{'path':str(ROOT)}}).execute()
            except Exception as exc:failure=type(exc).__name__
            nbformat.write(notebook,path)
            errors=[o for c in notebook.cells for o in c.get('outputs',[]) if o.output_type=='error']
            report['notebooks'].append({'file':str(path.relative_to(ROOT)),'executed_cells':sum(c.get('execution_count') is not None for c in notebook.cells if c.cell_type=='code'),'errors':[o.ename for o in errors],'runner_error':failure})
            print('FAIL' if failure else 'PASS',path.name, [o.ename for o in errors],flush=True)
    for entry in json.loads((ROOT/'data/provenance.json').read_text()):
        assert hashlib.sha256((ROOT/entry['copy']).read_bytes()).hexdigest()==entry['sha256']
    report['checks']['original_copy_sha256']='PASS'
    from labs.unit03 import load_pages,page_chunks
    assert len(load_pages())==2
    assert not any('학교 연계' in d.page_content and '120분' in d.page_content for d in page_chunks())
    report['checks']['korean_pdf_page_boundary']='PASS'
    # 시작 화면은 버튼을 누르기 전 API 요청을 만들지 않는다.
    from streamlit.testing.v1 import AppTest
    for name in ['unit02_notice','unit03_boundary','unit04_festival','unit05_podcast','unit06_evaluation']:
        app=AppTest.from_file(str(ROOT/f'apps/{name}.py')).run()
        assert not app.exception, name
        report['checks'][name+'_startup']='PASS'
    key=os.environ.pop('OPENAI_API_KEY')
    try:
        try:require_key()
        except RuntimeError:report['checks']['missing_key_explicit_error']='PASS'
        else:raise AssertionError('missing key accepted')
        for n in range(1,7):
            student=nbformat.read(ROOT/f'notebooks/unit{n:02d}-student.ipynb',as_version=4)
            setup=next(c.source for c in student.cells if c.cell_type=='code')
            try:exec(compile(setup,'student-setup','exec'),{})
            except RuntimeError:pass
            else:raise AssertionError('student setup accepted missing key')
        report['checks']['all_student_setup_require_key']='PASS'
    finally:os.environ['OPENAI_API_KEY']=key
    calls=[json.loads(line) for line in audit.read_text().splitlines()[start:]]
    report['api_calls']=calls
    report['units_with_real_calls']=sorted({c['unit'] for c in calls})
    report['status']='PASS' if all(not n['runner_error'] and not n['errors'] for n in report['notebooks']) and report['units_with_real_calls']==[f'unit{n:02d}' for n in range(1,7)] else 'FAIL'
    report['limitations']=['LangSmith cloud upload: not run','Actual transient API failure/retry: only if observed in notebook','Browser evidence separately recorded','InMemorySaver restart persistence: unsupported','Windows and clean dependency installation: not tested','Student TODO completion is a learner task; setup and solution parity checked']
    (ROOT/'evidence/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(report['status'],len(calls),'actual API requests')
    if report['status']!='PASS':raise SystemExit(1)
if __name__=='__main__':main()
