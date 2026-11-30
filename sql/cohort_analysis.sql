-- First observation in the filtered release. Exact-day return to any pool video.
WITH visits AS (SELECT DISTINCT day, user_id FROM raw_log),
cohort AS (SELECT user_id, min(day) AS first_day FROM visits GROUP BY user_id),
horizon AS (SELECT max(day) AS last_day FROM visits)
SELECT first_day, count(*) AS cohort_users,
       CASE WHEN first_day + 1 <= last_day THEN count(d1.user_id) / count(*) END AS d1_observed_return,
       CASE WHEN first_day + 7 <= last_day THEN count(d7.user_id) / count(*) END AS d7_observed_return
FROM cohort CROSS JOIN horizon
LEFT JOIN visits d1 ON d1.user_id = cohort.user_id AND d1.day = first_day + 1
LEFT JOIN visits d7 ON d7.user_id = cohort.user_id AND d7.day = first_day + 7
GROUP BY first_day, last_day ORDER BY first_day;
