-- Pooled rates weight exposures. The North Star weights observed user-days.
SELECT CASE WHEN day < DATE '2022-05-02' THEN 'Apr 25 - May 1' ELSE 'May 2 - May 8' END AS week,
       sum(exposures)::BIGINT AS exposures, sum(observed_users)::BIGINT AS user_days,
       sum(valid_playback)::BIGINT AS valid_plays,
       sum(avg_watch_seconds*valid_playback)/sum(valid_playback) AS avg_watch_seconds,
       sum(meaningful_views_per_user*observed_users)/sum(observed_users) AS meaningful_views_per_user_day,
       sum(meaningful_rate*valid_playback)/sum(valid_playback) AS meaningful_rate,
       sum(completion_rate*valid_playback)/sum(valid_playback) AS completion_rate,
       sum(negative_rate*exposures)/sum(exposures) AS negative_rate,
       sum(mean_distinct_creators_per_user*observed_users)/sum(observed_users) AS mean_creators
FROM daily WHERE is_rand = 0 AND day BETWEEN DATE '2022-04-25' AND DATE '2022-05-08'
GROUP BY week ORDER BY week;
