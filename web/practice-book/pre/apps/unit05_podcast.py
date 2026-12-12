from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from labs.unit05 import make_graph,start,resume,config
st.set_page_config(page_title='팟캐스트 검수 대기',layout='wide')
st.title('팟캐스트 스레드 교차 재개')
st.caption('Unit 05 · 실제 LangGraph / InMemorySaver / interrupt_before · 실제 API 대본 생성 · 외부 발행 없음')
from labs.live import require_key
try:require_key()
except RuntimeError as exc:st.error(str(exc));st.stop()
if 'graph' not in st.session_state: st.session_state.graph=make_graph()
graph=st.session_state.graph
rows=json.loads((Path(__file__).resolve().parents[1]/'data/podcast-episodes.json').read_text(encoding='utf-8'))
selected=st.selectbox('스레드',[r['thread_id'] for r in rows])
row=next(r for r in rows if r['thread_id']==selected)
snapshot=graph.get_state(config(selected))
st.write('에피소드:',row['title'])
if st.button('초안 만들고 중단',disabled=bool(snapshot.values)):
    try:start(graph,selected,row['title'],row['minutes']); st.rerun()
    except Exception as exc:st.error('실제 API 오류: '+type(exc).__name__)
approved=st.checkbox('내용 확인 완료',key='approved-'+selected)
if st.button('선택 스레드 재개',disabled=snapshot.next!=('publish',)):
    resume(graph,selected,approved); st.rerun()
for item in rows:
    state=graph.get_state(config(item['thread_id']))
    st.subheader(item['thread_id'])
    st.json({'values':state.values,'next':list(state.next)})
st.caption('메모리 체크포인터이므로 서버 재시작 시 소실됩니다. thread_id는 인증·소유권 검증을 대신하지 않습니다.')
