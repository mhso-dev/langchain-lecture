"""Execute all answer notebooks against the real dedicated local PostgreSQL."""
import argparse, csv, hashlib, json, os, platform, sys
from datetime import datetime, timezone
from pathlib import Path
import nbformat
from nbclient import NotebookClient
import psycopg, psycopg_pool
from lab import ROOT, connect, reset, snapshot, TABLES, state
from generate_data import generate

def fingerprints():
    with connect() as conn:
        return {t:hashlib.sha256(json.dumps(conn.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall(),default=str,ensure_ascii=False).encode()).hexdigest() for t in TABLES}

def main():
    from model_review import load_key_only, require_api_key
    parser=argparse.ArgumentParser()
    parser.add_argument('--key-file', type=Path)
    parser.add_argument('--audit-saved', action='store_true', help='Audit previously executed notebooks; do not call the API again')
    args=parser.parse_args()
    if args.key_file: load_key_only(args.key_file)
    require_api_key(interactive=False)
    before_manifest=(ROOT/'data/manifest.json').read_bytes()
    generate()
    assert before_manifest==(ROOT/'data/manifest.json').read_bytes(),'CSV generation is not deterministic'
    reset(); baseline=fingerprints();counts=snapshot()
    with connect() as conn: version=conn.execute('SELECT version()').fetchone()[0]
    env=os.environ.copy();env['PATH']=str(Path(sys.executable).parent)+os.pathsep+env['PATH']
    runs=[]
    for track in ['answers', 'starter']:
        for day in [1,2,3]:
            path=ROOT/track/f'day{day}.ipynb'
            nb=nbformat.read(path,as_version=4)
            client=NotebookClient(nb,timeout=150,kernel_name='python3',resources={'metadata':{'path':str(ROOT)}})
            if not args.audit_saved: client.execute(env=env)
            nbformat.write(nb,path)
            errors=[o for cell in nb.cells for o in cell.get('outputs',[]) if o.output_type=='error']
            assert not errors
            assert fingerprints()==baseline,f'Day {day} changed baseline data'
            runs.append({'notebook':str(path.relative_to(ROOT)),'code_cells':sum(c.cell_type=='code' for c in nb.cells),'errors':len(errors),'all_code_cells_executed':all(c.execution_count is not None for c in nb.cells if c.cell_type=='code'),'baseline_unchanged':True})
            print(f'{track} Day {day}: '+('saved output audit' if args.audit_saved else 'executed')+', no notebook errors, baseline unchanged',flush=True)
    expected={f'm{i:02}':json.loads((ROOT/'outputs'/f'm{i:02}.json').read_text()) for i in range(1,19)}
    # Independent CSV oracles for SQL: compare computed results, not self-written expectations.
    from collections import Counter, defaultdict
    raw={t:list(csv.DictReader((ROOT/'data'/f'{t}.csv').open(encoding='utf-8'))) for t in TABLES}
    assert [r['member_id'] for r in expected['m02']]==[4,8,12,16,20]
    assert expected['m03'][0]['june_sessions']==30
    assert [r['session_id'] for r in expected['m05']]==list(range(16,193,16))
    counts_by_status=Counter(r['status'] for r in raw['reservations'])
    assert {r['status']:r['reservations'] for r in expected['m06']}==dict(counts_by_status)
    rmap={r['reservation_id']:r for r in raw['reservations']}
    smap={r['session_id']:r for r in raw['sessions']}
    cmap={r['class_id']:r for r in raw['classes']}
    stmap={r['studio_id']:r for r in raw['studios']}
    net=defaultdict(int)
    for p in raw['payments']:
        st=stmap[cmap[smap[rmap[p['reservation_id']]['session_id']]['class_id']]['studio_id']]['name']
        net[st]+=int(p['amount_won'])*(1 if p['kind']=='charge' else -1)
    assert {r['name']:int(r['net_received_won']) for r in expected['m07']}==dict(net)
    assert sum(net.values())==68975000
    assert expected['m08']==[{'mismatches':0}] and expected['m09']==[{'inconsistent_sessions':0}]
    assert sum(r['attended']+r['absent'] for r in expected['m10'])==len(raw['attendance'])
    assert expected['m18']==[{'cancelled_nonzero':0,'waitlist_paid':0}]
    (ROOT/'data/expected.json').write_text(json.dumps(expected,ensure_ascii=False,indent=2)+'\n')
    for key,rows in expected.items():
        if isinstance(rows,list) and rows and isinstance(rows[0],dict):
            with (ROOT/'outputs'/f'{key}.csv').open('w',newline='',encoding='utf-8-sig') as f:
                writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    # Operational recovery: intentionally change one value only in the dedicated lab.
    with connect() as conn:
        conn.execute("UPDATE members SET display_name='복구 훈련' WHERE member_id=1")
        plan=conn.execute('EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT) SELECT * FROM reservations WHERE member_id=42').fetchall()
        dictionary=conn.execute("SELECT table_name,column_name,data_type,is_nullable FROM information_schema.columns WHERE table_schema='workshop' ORDER BY table_name,ordinal_position").fetchall()
    assert fingerprints()!=baseline
    reset();assert fingerprints()==baseline
    (ROOT/'evidence/query-plan.txt').write_text('\n'.join(row[0] for row in plan)+'\n')
    (ROOT/'evidence/columns.json').write_text(json.dumps(dictionary,ensure_ascii=False,indent=2)+'\n')
    from audit_model_results import audit
    model_audit=audit()
    report={'saved_output_audit_only':args.audit_saved, 'openai': model_audit, 'verified_at_utc' :datetime.now(timezone.utc).isoformat(),'engine':version,'python':platform.python_version(),'psycopg':psycopg.__version__,'psycopg_pool':psycopg_pool.__version__,'host':'127.0.0.1','port':state()['port'],'counts':counts,'deterministic_csv':True,'independent_csv_oracles':True,'notebooks':runs,'full_table_fingerprints':baseline,'reset_restores_full_fingerprints':True,'concurrency':expected['m15'],'rollback':expected['m13'],'async_pool':expected['m17'],'limitations':['Linux Docker Desktop backend on macOS only; Windows native execution not tested','Shared services were inventoried but their business data was not read','No external payment service; SQL transactions do not roll back external calls','Administrative lab role; production least-privilege permissions are an additional exercise']}
    (ROOT/'evidence/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Recovery fingerprints matched. Evidence saved.',flush=True)
if __name__=='__main__': main()
