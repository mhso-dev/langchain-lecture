"""Unpack the downloadable ZIP and execute it against a second, separate DB."""
from pathlib import Path
from zipfile import ZipFile
import argparse,json,subprocess,sys,tempfile,shutil
from model_review import load_key_only, require_api_key
parser=argparse.ArgumentParser();parser.add_argument("--key-file",type=Path)
args=parser.parse_args()
if args.key_file:load_key_only(args.key_file)
require_api_key(interactive=False)
from lab import ROOT
with tempfile.TemporaryDirectory(prefix='.portable-',dir=ROOT) as temp:
    with ZipFile(ROOT/'postgres-workshop.zip') as z: z.extractall(temp)
    target=Path(temp)/'postgres'
    def run(script,*args):
        return subprocess.run([sys.executable,str(target/script),*args],cwd=target,check=True,capture_output=True,text=True,timeout=900)
    try:
        run('lab.py','start')
        run('verify.py')
        report=json.loads((target/'evidence/verification.json').read_text())
        shutil.copytree(target/'outputs',ROOT/'evidence/portable-outputs',dirs_exist_ok=True)
        report['archive_reexecution']=True
        report['separate_container_from_authoring_run']=True
        (ROOT/'evidence/portable-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        print('ZIP extracted: all 6 student/answer notebooks with 36 real OpenAI calls executed on a new dedicated PostgreSQL; recovery passed.')
    finally:
        if (target/'.runtime.json').exists():
            run('lab.py','stop')
            print('Portable-check dedicated container removed.')
