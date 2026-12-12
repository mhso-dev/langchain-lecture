-- 좌석 보존식과 매진 판단
-- 모든 회차의 capacity = seats_left + 활성 예약 수가 성립하는지 검증하세요.
-- 검산: inconsistent_sessions = 0
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
SELECT COUNT(*) AS inconsistent_sessions FROM (SELECT s.session_id,s.capacity,s.seats_left,COUNT(r.reservation_id) FILTER(WHERE r.status IN ('confirmed','completed','no_show')) AS occupied FROM sessions s LEFT JOIN reservations r USING(session_id) GROUP BY s.session_id) x WHERE capacity<>seats_left+occupied;
