"""Dedicated PostgreSQL lifecycle. Never accepts an external DSN or shared service."""
from pathlib import Path
import csv, hashlib, json, os, secrets, subprocess, sys, time
import psycopg
from psycopg.conninfo import make_conninfo
ROOT=Path(__file__).resolve().parent
STATE=ROOT/'.runtime.json'
LABEL='org.unit08.workshop-lab'
TABLES=['studios','members','classes','sessions','reservations','reservation_events','payments','attendance']

def docker(*args):
    return subprocess.check_output(['docker',*args],text=True).strip()

def state():
    if not STATE.exists(): raise RuntimeError('먼저 python lab.py start 를 실행하세요.')
    cfg=json.loads(STATE.read_text())
    item=json.loads(docker('inspect',cfg['container_id']))[0]
    ports=item['NetworkSettings']['Ports'].get('5432/tcp') or []
    if item['Config']['Labels'].get(LABEL)!=cfg['token']: raise RuntimeError('전용 컨테이너 표식 불일치')
    if item['Id']!=cfg['container_id'] or not item['State']['Running']: raise RuntimeError('전용 컨테이너 중지 또는 ID 불일치')
    if not (len(ports)==1 and ports[0]['HostIp']=='127.0.0.1' and int(ports[0]['HostPort'])==cfg['port']): raise RuntimeError('포트 불일치')
    if cfg['database']!='workshop_lab' or cfg['user']!='workshop_student': raise RuntimeError('실습 DB/사용자 불일치')
    return cfg

def dsn():
    cfg=state()
    return make_conninfo(host='127.0.0.1',port=cfg['port'],dbname=cfg['database'],user=cfg['user'],password=cfg['password'],connect_timeout=5,options='-c search_path=workshop -c timezone=Asia/Seoul -c statement_timeout=10000 -c lock_timeout=5000',application_name='unit08-workshop')

def connect(): return psycopg.connect(dsn(),autocommit=True)

def start():
    if STATE.exists():
        state(); print('기존 전용 실습 DB 사용'); return
    token=secrets.token_hex(12)
    password=secrets.token_urlsafe(24)
    name='unit08-workshop-'+token[:10]
    cid=docker('run','-d','--name',name,'--label',f'{LABEL}={token}','--publish','127.0.0.1::5432','--tmpfs','/var/lib/postgresql/data:rw,size=256m','--memory','384m','--cpus','1','-e','POSTGRES_DB=workshop_lab','-e','POSTGRES_USER=workshop_student','-e',f'POSTGRES_PASSWORD={password}','postgres:16-alpine')
    item=json.loads(docker('inspect',cid))[0]
    port=int(item['NetworkSettings']['Ports']['5432/tcp'][0]['HostPort'])
    cfg=dict(container_id=item['Id'],name=name,token=token,port=port,password=password,database='workshop_lab',user='workshop_student')
    fd=os.open(STATE,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f: json.dump(cfg,f)
    for _ in range(60):
        try:
            with connect() as conn: conn.execute('SELECT 1')
            print(f'전용 PostgreSQL 시작: 127.0.0.1:{port}; 임시 저장소'); return
        except psycopg.OperationalError: time.sleep(.5)
    raise RuntimeError('시작 시간 초과. .runtime.json은 정리용으로 보존됩니다.')

def reset():
    manifest=json.loads((ROOT/'data/manifest.json').read_text())
    for table in TABLES:
        assert hashlib.sha256((ROOT/'data'/f'{table}.csv').read_bytes()).hexdigest()==manifest['tables'][table]['sha256'],f'{table} CSV hash mismatch'
    with connect() as conn,conn.transaction():
        if conn.execute('SELECT current_database()').fetchone()[0]!='workshop_lab': raise RuntimeError('실습 DB 불일치')
        conn.execute((ROOT/'schema.sql').read_text())
        for table in TABLES:
            with conn.cursor().copy(f'COPY {table} FROM STDIN WITH (FORMAT CSV, HEADER true)') as copy:
                copy.write((ROOT/'data'/f'{table}.csv').read_bytes())
            count=conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
            assert count==manifest['tables'][table]['rows']
    print('전용 workshop 스키마: 8개 CSV 복구 완료')

def stop():
    cfg=state()  # validates exact ID, label, localhost binding and running state
    docker('rm','-f',cfg['container_id'])
    STATE.unlink()
    print('전용 컨테이너만 제거. 다른 컨테이너·포트·볼륨은 변경하지 않음.')

def snapshot():
    with connect() as conn:
        return {table:conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0] for table in TABLES}

if __name__=='__main__':
    action=sys.argv[1] if len(sys.argv)>1 else 'status'
    if action=='start': start()
    elif action=='reset': reset()
    elif action=='stop': stop()
    elif action=='status':
        cfg=state(); print(json.dumps({'name':cfg['name'],'host':'127.0.0.1','port':cfg['port'],'counts':snapshot()},ensure_ascii=False,indent=2))
    else: raise SystemExit('사용법: python lab.py start|reset|status|stop')
