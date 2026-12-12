-- 날짜 경계와 NULL 읽기
-- 6월 수업과 체크인 없는 출석행을 구별하세요.
-- 검산: 30건, 2026-06-01 ~ 2026-06-30
-- 관찰 예제: 먼저 실행한 뒤 과제 조건에 맞게 직접 수정하세요.
SELECT COUNT(*) AS june_sessions,MIN(starts_at)::date AS first_day,MAX(starts_at)::date AS last_day FROM sessions WHERE starts_at>='2026-06-01 00:00+09' AND starts_at<'2026-07-01 00:00+09';
