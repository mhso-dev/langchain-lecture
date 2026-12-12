"""Run from postgres/: streamlit run answers/explorer.py --server.address 127.0.0.1"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import pandas as pd
import streamlit as st
from lab import connect
st.set_page_config(page_title='공방 예약 장부 탐색',page_icon='🏺',layout='wide')
st.title('공방 예약 장부 탐색')
st.caption('Unit 08 · 합성 데이터 · 2026년 1–7월 · 전용 로컬 PostgreSQL 실시간 조회')
month=st.sidebar.selectbox('수업 월',[0,1,2,3,4,5,6,7],format_func=lambda x:'전체 기간' if x==0 else f'{x}월')
status=st.sidebar.selectbox('예약 상태',['all','completed','confirmed','cancelled','no_show','waitlisted'])
try:
    with connect() as conn,conn.transaction():
        conn.execute('SET TRANSACTION READ ONLY')
        cursor=conn.execute('''WITH money AS (
            SELECT reservation_id,SUM(CASE WHEN kind='charge' THEN amount_won ELSE -amount_won END) AS net
            FROM payments GROUP BY reservation_id)
            SELECT r.reservation_id,st.name AS studio,c.title,s.starts_at,r.status,
                   m.display_name,COALESCE(p.net,0) AS net_received_won
            FROM reservations r JOIN members m USING(member_id)
            JOIN sessions s USING(session_id) JOIN classes c USING(class_id)
            JOIN studios st USING(studio_id) LEFT JOIN money p USING(reservation_id)
            WHERE (%s=0 OR EXTRACT(MONTH FROM s.starts_at)=%s)
              AND (%s='all' OR r.status=%s)
            ORDER BY r.reservation_id''',(month,month,status,status))
        df=pd.DataFrame(cursor.fetchall(),columns=[x.name for x in cursor.description])
    a,b,c=st.columns(3)
    a.metric('선택된 예약',f'{len(df):,}건')
    b.metric('순수납액',f'{int(df.net_received_won.sum()):,}원')
    c.metric('공방 수',f'{df.studio.nunique()}곳')
    st.subheader('공방별 예약 수')
    st.bar_chart(df.groupby('studio').size().rename('예약 수'))
    st.caption('취소·대기를 포함한 신청 건수입니다. 좌석 점유 수나 출석률과는 다릅니다.')
    st.subheader('필터 결과')
    st.dataframe(df,hide_index=True,width='stretch')
    st.download_button('현재 결과 CSV 다운로드',df.to_csv(index=False).encode('utf-8-sig'),'workshop-filtered.csv','text/csv')
except Exception as exc:
    st.error('전용 DB가 준비되지 않았습니다. postgres 폴더에서 python lab.py start 후 python lab.py reset을 실행하세요.')
    st.caption(type(exc).__name__)
