"""검증 전용 서버만 시작/종료한다. 다른 실행 중인 서버는 변경하지 않는다."""
from pathlib import Path
import subprocess,sys,socket,time,urllib.request
ROOT=Path(__file__).resolve().parents[1]
ports=[18500,18502,18503,18504,18505,18506]
for port in ports:
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        try:sock.bind(('127.0.0.1',port))
        except OSError:raise SystemExit(f'포트 {port} 사용 중: 기존 서버를 중단하지 말고 스크립트의 검증 포트를 바꾸세요.')
processes=[];logs=[]
try:
    for port,name in zip(ports,['book','unit02_notice','unit03_boundary','unit04_festival','unit05_podcast','unit06_evaluation']):
        log=(ROOT/f'evidence/server-{name}.log').open('w');logs.append(log)
        cmd=[sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1'] if name=='book' else [sys.executable,'-m','streamlit','run',f'apps/{name}.py','--server.port',str(port),'--server.address','127.0.0.1','--server.headless','true','--browser.gatherUsageStats','false']
        processes.append(subprocess.Popen(cmd,cwd=ROOT,stdout=log,stderr=log))
    for port in ports:
        for attempt in range(60):
            try:
                urllib.request.urlopen(f'http://127.0.0.1:{port}',timeout=1);break
            except Exception:time.sleep(.2)
        else:raise RuntimeError(f'{port} 시작 실패')
    subprocess.run(['node',str(ROOT/'scripts/browser_check.cjs')],check=True,cwd=ROOT)
finally:
    for process in processes:process.terminate()
    for process in processes:
        try:process.wait(timeout=5)
        except subprocess.TimeoutExpired:process.kill()
    for log in logs:log.close()
