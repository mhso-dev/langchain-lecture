-- 출석률의 분모 정하기
-- 공방별 출석·결석·출석률을 집계하세요.
-- 검산: 공방 3행. attended+absent의 총합 1313.
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
SELECT st.name,COUNT(*) FILTER(WHERE a.outcome='attended') AS attended,COUNT(*) FILTER(WHERE a.outcome='absent') AS absent,ROUND(100.0*COUNT(*) FILTER(WHERE a.outcome='attended')/NULLIF(COUNT(*),0),1) AS attendance_pct FROM attendance a JOIN reservations r USING(reservation_id) JOIN sessions s USING(session_id) JOIN classes c USING(class_id) JOIN studios st USING(studio_id) GROUP BY st.name ORDER BY st.name;
