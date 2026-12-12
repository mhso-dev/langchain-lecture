-- 예약이 없는 수업도 보고하기
-- 예약이 한 번도 없는 수업 회차와 미예약 회원을 찾으세요.
-- 검산: 12행. session_id 16, 32, …, 192.
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
SELECT s.session_id,s.starts_at::date AS session_day FROM sessions s LEFT JOIN reservations r USING(session_id) WHERE r.reservation_id IS NULL ORDER BY s.session_id;
