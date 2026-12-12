-- 매출 장부와 JOIN 중복 합계
-- 공방별 순수납액을 구하고 잘못된 다중 JOIN 집계와 비교하세요.
-- 검산: 공방 3행. 총액은 payments 단독 순액과 같아야 함.
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
WITH paid AS (SELECT reservation_id,SUM(CASE WHEN kind='charge' THEN amount_won ELSE -amount_won END) AS net FROM payments GROUP BY reservation_id) SELECT st.name,SUM(p.net) AS net_received_won FROM paid p JOIN reservations r USING(reservation_id) JOIN sessions s USING(session_id) JOIN classes c USING(class_id) JOIN studios st USING(studio_id) GROUP BY st.name ORDER BY st.name;
