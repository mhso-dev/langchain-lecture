"""Scan deliverables for the actual key in memory; report booleans/counts only."""
import argparse, json, os
from zipfile import ZipFile
from model_review import ROOT, load_key_only, require_api_key
from package import allowed
parser=argparse.ArgumentParser();parser.add_argument('--key-file',required=True)
args=parser.parse_args();load_key_only(args.key_file);require_api_key(interactive=False)
needle=os.environ['OPENAI_API_KEY'].encode()
files=0;entries=0;hits=0;excluded_entries=0
for path in ROOT.rglob('*'):
    if not path.is_file() or not allowed(path):continue
    files+=1
    hits+=needle in path.read_bytes()
    if path.suffix=='.zip':
        with ZipFile(path) as archive:
            for entry in archive.namelist():
                entries+=1
                parts=entry.split('/')
                excluded_entries+=any(x.startswith('.env') or x in {'.runtime.json','.venv','__pycache__'} for x in parts)
                hits+=needle in archive.read(entry)
report={'files_scanned':files,'archive_entries_scanned':entries,'api_key_occurrences':hits,
        'forbidden_archive_entries':excluded_entries,'secret_material_recorded':False}
(ROOT/'evidence/secret-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
assert hits==0 and excluded_entries==0
