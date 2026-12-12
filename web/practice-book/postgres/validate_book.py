"""Check local downloads, output parity, notebook state and archive exclusions."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from zipfile import ZipFile
import hashlib,html,json
import nbformat
ROOT=Path(__file__).resolve().parent
class Links(HTMLParser):
    def __init__(self): super().__init__();self.links=[];self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        for key in ('href','src'):
            if key in a:self.links.append(a[key])

def main():
    htmls={p.name:p for p in ROOT.glob('*.html')}
    parsed={name:Links() for name in htmls}
    for name,p in htmls.items():parsed[name].feed(p.read_text())
    count=0
    for name,parser in parsed.items():
        for link in parser.links:
            url=urlsplit(link)
            if url.scheme or url.netloc:continue
            target=ROOT/unquote(url.path) if url.path else htmls[name]
            assert target.exists(),f'{name}: missing {link}'
            if url.fragment and target.name in parsed: assert url.fragment in parsed[target.name].ids,f'bad anchor {link}'
            count+=1
    code_cells=0;outputs=0;model_calls=0
    for track,page in [('answers','solutions.html'),('starter','students.html')]:
        rendered=(ROOT/page).read_text()
        for path in (ROOT/track).glob('day*.ipynb'):
            nb=nbformat.read(path,as_version=4);nbformat.validate(nb)
            for cell in nb.cells:
                if cell.cell_type!='code':continue
                assert cell.execution_count is not None
                assert html.escape(cell.source) in rendered
                code_cells+=1
                if '= review_result(' in cell.source:model_calls+=1
                for output in cell.outputs:
                    assert output.output_type!='error'
                    text=output.get('text') if output.output_type=='stream' else output.get('data',{}).get('text/plain')
                    if text is not None: assert html.escape(text) in rendered;outputs+=1
    assert model_calls==36
    with ZipFile(ROOT/'postgres-workshop.zip') as z:
        names=z.namelist()
        assert all('/.runtime.json' not in n and '/.venv/' not in n and '/__pycache__/' not in n and '/.env' not in n for n in names)
        assert z.testzip() is None
        for filename in ['index.html','dictionary.html','solutions.html','students.html','model_review.py','answers/day1.ipynb','answers/day2.ipynb','answers/day3.ipynb','starter/day1.ipynb','starter/day2.ipynb','starter/day3.ipynb']:
            assert z.read('postgres/'+filename)==(ROOT/filename).read_bytes()
    report={'live_model_cells':model_calls,'local_links_checked':count,'notebook_code_cells_matched':code_cells,'saved_outputs_matched':outputs,'archive_files':len(names),'archive_credentials_excluded':True,'archive_current_contents':True}
    (ROOT/'evidence/book-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
if __name__=='__main__':main()
