SELECT is_rand, u.user_active_degree,
       CASE WHEN duration_ms <= 15000 THEN 'Up to 15 s'
            WHEN duration_ms <= 30000 THEN '15-30 s' ELSE 'Over 30 s' END AS duration_band,
       count(*) AS valid_exposures, count(DISTINCT p.user_id) AS users,
       avg(meaningful) AS meaningful_rate, avg(completed) AS completion_rate,
       avg(quick_skip) AS quick_skip_rate
FROM playback p JOIN users u USING(user_id)
WHERE day >= DATE '2022-04-22' AND meaningful IS NOT NULL
GROUP BY ALL ORDER BY is_rand, user_active_degree, duration_band;
