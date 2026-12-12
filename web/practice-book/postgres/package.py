"""Build portable downloads excluding local credentials and environments."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
ROOT=Path(__file__).resolve().parent

def allowed(path):
    rel=path.relative_to(ROOT)
    return not any(part.startswith(('.env', '.portable-')) for part in rel.parts) and not any(part in {'.venv','__pycache__','.ipynb_checkpoints','.runtime.json'} for part in rel.parts)

def archive(name,files,prefix=''):
    with ZipFile(ROOT/name,'w',ZIP_DEFLATED) as z:
        for path in sorted(files):
            if path.is_file() and allowed(path): z.write(path,prefix+path.relative_to(ROOT).as_posix())

if __name__=='__main__':
    archive('data.zip',(ROOT/'data').rglob('*'))
    archive('outputs.zip',list((ROOT/'outputs').rglob('*'))+list((ROOT/'evidence').rglob('*')))
    archive('postgres-workshop.zip',(p for p in ROOT.rglob('*') if p.name!='postgres-workshop.zip'),prefix='postgres/')
    with ZipFile(ROOT/'postgres-workshop.zip') as z:
        names=z.namelist()
        assert not any('/.venv/' in n or '/.runtime.json' in n for n in names)
        assert 'postgres/answers/day3.ipynb' in names
        assert z.testzip() is None
        print(json.dumps({'files':len(names),'bytes':(ROOT/'postgres-workshop.zip').stat().st_size,'credentials_excluded':True}))
