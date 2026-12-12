-- JOIN으로 예약 확인서 만들기
SELECT r.reservation_id,m.display_name,st.name AS studio,c.title,r.status FROM reservations r JOIN members m USING(member_id) JOIN sessions s USING(session_id) JOIN classes c USING(class_id) JOIN studios st USING(studio_id) WHERE r.reservation_id<=5 ORDER BY r.reservation_id;
