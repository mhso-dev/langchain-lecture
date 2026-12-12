-- JOIN으로 예약 확인서 만들기
-- 예약 번호 1~5의 이름·공방·수업·상태를 한 표로 만드세요.
-- 검산: 5행. 각 예약이 한 번씩 나타남.
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
SELECT r.reservation_id,m.display_name,st.name AS studio,c.title,r.status FROM reservations r JOIN members m USING(member_id) JOIN sessions s USING(session_id) JOIN classes c USING(class_id) JOIN studios st USING(studio_id) WHERE r.reservation_id<=5 ORDER BY r.reservation_id;
