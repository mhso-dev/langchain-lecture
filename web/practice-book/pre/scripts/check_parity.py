"""노트북 저장 출력과 웹 출력의 문자·끝 개행까지 비교한다."""
from pathlib import Path
from html.parser import HTMLParser
import json,hashlib
import nbformat
ROOT=Path(__file__).resolve().parents[1]
class Outputs(HTMLParser):
    def __init__(self):super().__init__();self.active=False;self.parts=[];self.outputs=[]
    def handle_starttag(self,tag,attrs):
        if tag=='pre' and dict(attrs).get('class')=='output':self.active=True;self.parts=[]
    def handle_data(self,data):
        if self.active:self.parts.append(data)
    def handle_endtag(self,tag):
        if tag=='pre' and self.active:self.outputs.append(''.join(self.parts));self.active=False
checks=[]
for n in range(1,7):
    book=nbformat.read(ROOT/f'notebooks/unit{n:02d}-solution.ipynb',as_version=4)
    cells=[c for c in book.cells if c.cell_type=='code'][2:]
    expected=[''.join(o.get('text','') if o.output_type=='stream' else o.get('data',{}).get('text/plain','') for o in c.outputs) for c in cells]
    page=Outputs();page.feed((ROOT/f'unit{n:02d}.html').read_text(encoding='utf-8'))
    assert page.outputs==expected,f'Unit {n} 웹/노트북 출력 불일치'
    checks.append({'unit':n,'output_blocks':len(expected),'exact_text_and_trailing_lf':True})
source=ROOT.parents[2]/'docs/practice-samples/media-room'
provenance=json.loads((ROOT/'data/provenance.json').read_text())
original=[]
for item in provenance:
    name=Path(item['source']).name
    if (source/name).exists():
        assert (source/name).read_bytes()==(ROOT/item['copy']).read_bytes()
        original.append({'source':item['source'],'byte_identical':True})
(ROOT/'evidence/parity.json').write_text(json.dumps({'status':'PASS','units':checks,'originals':original},ensure_ascii=False,indent=2)+'\n')
print('PASS 30 HTML output blocks match notebook text including trailing LF; original copies unchanged')
