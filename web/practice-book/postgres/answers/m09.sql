-- 좌석 보존식과 매진 판단
SELECT COUNT(*) AS inconsistent_sessions FROM (SELECT s.session_id,s.capacity,s.seats_left,COUNT(r.reservation_id) FILTER(WHERE r.status IN ('confirmed','completed','no_show')) AS occupied FROM sessions s LEFT JOIN reservations r USING(session_id) GROUP BY s.session_id) x WHERE capacity<>seats_left+occupied;
