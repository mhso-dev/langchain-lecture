-- 이력에서 현재 상태 검산하기
-- 각 예약의 마지막 이력과 현재 상태가 같은지 검증하세요.
-- 검산: mismatches = 0
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
WITH ranked AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY reservation_id ORDER BY occurred_at DESC,event_id DESC) AS rn FROM reservation_events) SELECT COUNT(*) AS mismatches FROM reservations r LEFT JOIN ranked e ON e.reservation_id=r.reservation_id AND e.rn=1 WHERE e.to_status IS DISTINCT FROM r.status;
