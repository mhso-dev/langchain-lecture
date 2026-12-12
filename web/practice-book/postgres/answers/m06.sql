-- GROUP BY와 HAVING으로 운영 요약
SELECT status,COUNT(*) AS reservations FROM reservations GROUP BY status ORDER BY status;
