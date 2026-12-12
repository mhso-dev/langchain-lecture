from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from pydantic import ValidationError
from labs.unit02 import notices, inspect_notice,generate_notice,DATA
from labs.live import require_key
st.set_page_config(page_title='영화제 공지 검수함',layout='wide')
st.title('영화제 공지 검수함')
st.caption('Unit 02 · 실제 API 공지 생성 → Pydantic/사실 검사 → 사람 검수. F01~03은 별도 합성 반례입니다.')
try:require_key()
except RuntimeError as exc:st.error(str(exc));st.stop()
if st.button('실제 API 공지 만들기'):
    st.session_state.pop('live',None)
    try:
        parsed=generate_notice((DATA/'film-source.md').read_text(encoding='utf-8'))
        st.session_state.live={'id':'LIVE','title':parsed.title,'draft':parsed.body,'facts':notices()[0]['facts']}
        st.session_state.pop('body-LIVE',None)
        st.session_state.setdefault('reviews',{}).pop('LIVE',None)
        st.success('실제 API 공지 수신')
    except Exception as exc:st.error('실제 API 오류: '+type(exc).__name__)
if 'live' not in st.session_state:
    st.info('실제 API 공지를 먼저 생성하세요. 생성된 LIVE를 검수한 뒤 합성 반례와 비교합니다.')
    st.stop()
records=[st.session_state.live]+notices()
if 'reviews' not in st.session_state:st.session_state.reviews={}
selected=st.selectbox('검수할 공지',[r['id'] for r in records])
record=next(r for r in records if r['id']==selected)
st.info('원문 사실: '+', '.join(record['facts']))
body=st.text_area('후보 공지',value=record['draft'],key=f'body-{selected}')
try:
    result=inspect_notice({**record,'draft':body})
    st.write('구조 검사: 통과');st.write('키워드 검사: '+('통과' if result['keyword_ok'] else '누락 '+', '.join(result['missing'])))
    st.warning('키워드 포함만으로 사실이 보존되지는 않습니다. 의미를 직접 확인하세요.')
    valid=True
except ValidationError:
    st.error('구조 검사 실패: 본문은 1~120자로 입력하세요.');valid=False
note=st.text_input('검수 이유',key=f'note-{selected}')
left,right=st.columns(2)
if left.button('확인 기록',disabled=not valid):st.session_state.reviews[selected]={'판정':'확인','이유':note,'본문':body}
if right.button('반려 기록'):st.session_state.reviews[selected]={'판정':'반려','이유':note,'본문':body}
st.subheader('이번 브라우저 세션의 검수 기록');st.json(st.session_state.reviews)
st.caption('새 브라우저 세션이나 서버 재시작 후 영구 보존을 보장하지 않습니다.')
