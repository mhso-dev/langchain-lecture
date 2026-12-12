from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,zipfile,os
ROOT=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        for name,value in attrs:
            if name in {'href','src'} and value:self.links.append(value)
count=0
for page in ROOT.glob('*.html'):
    parser=Links();parser.feed(page.read_text(encoding='utf-8'))
    for link in parser.links:
        url=urlsplit(link)
        if url.scheme or not url.path:continue
        if url.path=='downloads/pre-practice.zip':continue
        target=(page.parent/unquote(url.path)).resolve()
        if not target.is_file():raise FileNotFoundError(f'{page.name}: {link}')
        count+=1
files=[p for p in ROOT.rglob('*') if p.is_file() and not any(x in p.parts for x in ['__pycache__','.venv','node_modules','downloads','.git']) and p.suffix not in {'.log','.pyc'} and not p.name.startswith('browser-debug') and p.name not in {'manifest.json','package-lock.json','package.json','with_project_key.py','browser-partial.json'} and not p.name.startswith('.env')]
manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
(ROOT/'evidence/manifest.json').write_text(json.dumps({'algorithm':'sha256','files':manifest,'local_links_checked':count},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files.append(ROOT/'evidence/manifest.json')
archive={}
for p in files:
    if p.name=='manifest.json':continue
    data=p.read_bytes()
    secret=os.environ.get('OPENAI_API_KEY','').encode()
    if secret:
        assert secret not in data, 'Credential content detected; abort packaging'
    if p.suffix in {'.py','.md','.html','.json','.jsonl','.ipynb','.txt','.cjs'}:
        import re
        assert not re.search(rb'sk-[A-Za-z0-9_-]{20,}',data), 'Possible credential content: '+str(p.relative_to(ROOT))
    if p.suffix=='.html':
        # 압축 해제본은 자기 자신을 다시 다운로드할 필요가 없다. 실행 안내로 연결한다.
        data=data.decode('utf-8').replace('href="downloads/pre-practice.zip"','href="README.md"').replace('교재·데이터·코드 전체 다운로드','다운로드한 교재 실행 안내').replace('데이터 포함 전체 ZIP','압축 해제 후 실행 안내').encode('utf-8')
    archive[str(p.relative_to(ROOT))]=data
archive['evidence/manifest.json']=json.dumps({'algorithm':'sha256','archive_html_links':'ZIP links replaced with README for offline use','files':{name:hashlib.sha256(data).hexdigest() for name,data in archive.items()}},ensure_ascii=False,indent=2).encode('utf-8')
with zipfile.ZipFile(ROOT/'downloads/pre-practice.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name,data in archive.items():z.writestr('pre/'+name,data)
with zipfile.ZipFile(ROOT/'downloads/pre-practice.zip') as z:
    assert z.testzip() is None
    assert 'pre/data/page-boundary-ko.pdf' in z.namelist()
print(f'PASS {count} local links; {len(files)} ZIP files; CRC checked')
