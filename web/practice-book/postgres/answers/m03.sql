-- 날짜 경계와 NULL 읽기
SELECT COUNT(*) AS june_sessions,MIN(starts_at)::date AS first_day,MAX(starts_at)::date AS last_day FROM sessions WHERE starts_at>='2026-06-01 00:00+09' AND starts_at<'2026-07-01 00:00+09';
