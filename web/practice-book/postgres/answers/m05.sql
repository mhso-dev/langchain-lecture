-- 예약이 없는 수업도 보고하기
SELECT s.session_id,s.starts_at::date AS session_day FROM sessions s LEFT JOIN reservations r USING(session_id) WHERE r.reservation_id IS NULL ORDER BY s.session_id;
