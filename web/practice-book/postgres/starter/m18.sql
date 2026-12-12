-- 운영 인수인계와 복구 훈련
-- 운영 점검 SQL, 복구 절차, 동시성 증거를 한 보고서로 제출하세요.
-- 검산: cancelled_nonzero=0, waitlist_paid=0.
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
WITH money AS (SELECT reservation_id,SUM(CASE WHEN kind='charge' THEN amount_won ELSE -amount_won END) AS net FROM payments GROUP BY reservation_id) SELECT COUNT(*) FILTER(WHERE r.status='cancelled' AND COALESCE(m.net,0)<>0) AS cancelled_nonzero,COUNT(*) FILTER(WHERE r.status='waitlisted' AND m.reservation_id IS NOT NULL) AS waitlist_paid FROM reservations r LEFT JOIN money m USING(reservation_id);
