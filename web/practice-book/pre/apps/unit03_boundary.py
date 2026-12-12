from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from labs.unit03 import search_boundary,format_context,explain_context
from labs.live import require_key
st.set_page_config(page_title='쪽 경계 근거 실험',layout='wide')
st.title('쪽 경계 근거 실험')
st.caption('Unit 03 · 실제 임베딩 API 검색 → 문맥 → 실제 생성 API 답변')
try:require_key()
except RuntimeError as exc:st.error(str(exc));st.stop()
mode=st.radio('문맥 조립',['쪽별 분할','공지 단위 연결'],horizontal=True)
query=st.text_input('질문','학교 연계 팀은 담당자 확인 후 120분 이용할 수 있나요?')
if st.button('근거 확인'):
    try:
        docs=search_boundary(query,joined=mode=='공지 단위 연결')
        st.write('실제 임베딩 유사도:',docs[0].metadata['similarity'])
        st.code(explain_context(format_context(docs),query))
        st.success('실제 API 답변 수신')
    except Exception as exc:st.error('실제 API 오류: '+type(exc).__name__)
