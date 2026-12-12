-- 조건과 정렬로 오늘의 대상 찾기
-- plus 회원 중 ID가 40 이하인 회원을 조회하고 안정적인 상위 5명을 뽑으세요.
-- 검산: ID 4, 8, 12, 16, 20
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
SELECT member_id,display_name,tier FROM members WHERE tier='plus' AND member_id<=40 ORDER BY member_id LIMIT 5;
