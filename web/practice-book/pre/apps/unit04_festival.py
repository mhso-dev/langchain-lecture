from pathlib import Path
import sys,json,asyncio
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from labs.unit04 import run_reviews
from labs.live import require_key
st.title('축제 검토 작업 흐름')
st.caption('Unit 04 · 실제 API 라우팅/병렬 검토 · 실제 일시 오류만 최대 한 번 재시도')
try:require_key()
except RuntimeError as exc:st.error(str(exc));st.stop()
rows=json.loads((Path(__file__).resolve().parents[1]/'data/festival-requests.json').read_text(encoding='utf-8'))
selected=st.selectbox('요청 ID',[r['id'] for r in rows])
if st.button('검토 실행'):
    try:
        result=asyncio.run(run_reviews(next(r for r in rows if r['id']==selected)))
        st.json(result);st.write('결론:',result['status'])
    except Exception as exc:st.error('실제 API 오류: '+type(exc).__name__)
