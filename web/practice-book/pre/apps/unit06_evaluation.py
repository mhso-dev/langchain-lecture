from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from labs.unit06 import evaluate,gate,diagnose,DATA
st.title('평가와 실패 진단실')
st.caption('Unit 06 · 실제 생성 API + 실제 LLM-as-a-Judge · 합성 골든 데이터셋/진단 자료 · LangSmith 업로드 미실행')
from labs.live import require_key
try:require_key()
except RuntimeError as exc:st.error(str(exc));st.stop()
mode=st.radio('검색 조건',['기준선: 날짜 무시','후보: 적용 날짜 필터'])
split=st.selectbox('데이터 분리',['dev','holdout'])
if st.button('평가 실행'):
    try:
        rows=evaluate(current=mode.startswith('후보'),split=split)
        st.dataframe([{k:r[k] for k in ['id','expected','actual','answer_ok','evidence_ok','judge_ok']} for r in rows]); st.write('판정:',gate(rows))
        for row in rows:
            with st.expander(row['id']+' 실제 답변·Judge 이유'): st.json(row)
        st.success(f'실제 생성 및 Judge 평가 완료: {mode} / {split}')
    except Exception as exc:st.error('실제 API 오류: '+type(exc).__name__)
st.subheader('같은 오답, 서로 다른 원인')
for trace in json.loads((DATA/'failure-traces.json').read_text(encoding='utf-8')):
    with st.expander(trace['id']+' · '+diagnose(trace)): st.json(trace)
