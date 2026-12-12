-- CSV를 관계형 장부로 옮기기
-- 8개 CSV의 행 수를 세고 데이터사전에서 PK와 FK를 표시하세요.
-- 검산: members 240, payments 2207, reservations 1976
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
SELECT 'members' AS table_name,COUNT(*) AS rows FROM members UNION ALL SELECT 'reservations',COUNT(*) FROM reservations UNION ALL SELECT 'payments',COUNT(*) FROM payments ORDER BY table_name;
