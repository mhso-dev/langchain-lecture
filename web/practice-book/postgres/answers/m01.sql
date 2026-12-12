-- CSV를 관계형 장부로 옮기기
SELECT 'members' AS table_name,COUNT(*) AS rows FROM members UNION ALL SELECT 'reservations',COUNT(*) FROM reservations UNION ALL SELECT 'payments',COUNT(*) FROM payments ORDER BY table_name;
