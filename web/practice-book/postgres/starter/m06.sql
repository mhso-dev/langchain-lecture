-- GROUP BY와 HAVING으로 운영 요약
-- 예약 상태별 건수와 정렬된 결과를 만들고 100건 이상인 상태를 고르세요.
-- 검산: 5개 상태의 합계 1976. 수치 전체는 expected.json.
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
SELECT status,COUNT(*) AS reservations FROM reservations GROUP BY status ORDER BY status;
