-- 조건과 정렬로 오늘의 대상 찾기
SELECT member_id,display_name,tier FROM members WHERE tier='plus' AND member_id<=40 ORDER BY member_id LIMIT 5;
