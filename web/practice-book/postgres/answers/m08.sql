-- 이력에서 현재 상태 검산하기
WITH ranked AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY reservation_id ORDER BY occurred_at DESC,event_id DESC) AS rn FROM reservation_events) SELECT COUNT(*) AS mismatches FROM reservations r LEFT JOIN ranked e ON e.reservation_id=r.reservation_id AND e.rn=1 WHERE e.to_status IS DISTINCT FROM r.status;
