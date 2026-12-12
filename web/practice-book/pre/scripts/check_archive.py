"""배포 ZIP의 파일 해시, 키 미포함, 학생 시작 셀과 모듈 import를 확인한다."""
from pathlib import Path
import tempfile,zipfile,json,hashlib,os,sys,subprocess,ast
import nbformat
ROOT=Path(__file__).resolve().parents[1]
archive=ROOT/'downloads/pre-practice.zip'
with tempfile.TemporaryDirectory(prefix='archive-',dir=ROOT) as temp:
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert not any(Path(n).name.startswith('.env') or Path(n).name=='with_project_key.py' for n in z.namelist())
        z.extractall(temp)
    base=Path(temp)/'pre'
    manifest=json.loads((base/'evidence/manifest.json').read_text())['files']
    for name,digest in manifest.items():
        assert hashlib.sha256((base/name).read_bytes()).hexdigest()==digest
    for p in base.rglob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
    # 키가 없는 학생 환경은 시작 단계에서 명확히 중단해야 한다.
    env=os.environ.copy();env.pop('OPENAI_API_KEY',None)
    code="""from pathlib import Path
import nbformat,importlib
for n in range(1,7):
    student=nbformat.read(Path(f'notebooks/unit{n:02d}-student.ipynb'),as_version=4)
    setup=next(c.source for c in student.cells if c.cell_type=='code')
    try:exec(compile(setup,'student-setup','exec'),{})
    except RuntimeError as exc:assert 'OPENAI_API_KEY' in str(exc)
    else:raise AssertionError('missing key accepted')
    importlib.import_module(f'labs.unit{n:02d}')
print('PASS 6 extracted student setup errors and imports')
"""
    subprocess.run([sys.executable,'-c',code],cwd=base,env=env,check=True)
    report={'status':'PASS','method':'Independent ZIP extraction, CRC and SHA256, Python parse, six student setup missing-key checks and imports',
            'file_hashes_verified':len(manifest),
            'key_files_included':False,'live_api_replayed_from_zip':False,
            'limitations':['No duplicate paid API execution: packaged notebooks retain fresh live results and source hashes match','Fresh dependency installation and Windows: not tested']}
(ROOT/'evidence/archive-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('PASS archive hash and extracted starter checks')
