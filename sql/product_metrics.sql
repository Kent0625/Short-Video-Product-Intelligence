WITH user_day AS (
    SELECT day, is_rand, user_id, count(*) AS exposures,
           count(meaningful) AS valid, sum(meaningful) AS views,
           coalesce(sum(play_time_ms) FILTER (WHERE meaningful IS NOT NULL), 0) AS watch_ms,
           sum(completed) AS completions, sum(quick_skip) AS quick_skips,
           sum(is_like) AS likes, sum(is_forward) AS shares, sum(is_follow) AS follows,
           sum(is_hate) AS negative, count(DISTINCT author_id) AS creators,
           count(author_id) AS credited_exposures
    FROM playback LEFT JOIN videos USING (video_id)
    GROUP BY day, is_rand, user_id
)
SELECT day, is_rand, sum(exposures)::BIGINT AS exposures, count(*) AS observed_users,
       sum(valid)::BIGINT AS valid_playback,
       sum(views) / count(*) AS meaningful_views_per_user,
       sum(views) / nullif(sum(valid), 0) AS meaningful_rate,
       sum(watch_ms) / nullif(sum(valid), 0) / 1000 AS avg_watch_seconds,
       sum(completions) / nullif(sum(valid), 0) AS completion_rate,
       sum(quick_skips) / nullif(sum(valid), 0) AS quick_skip_rate,
       sum(likes) / sum(exposures) AS like_rate,
       sum(shares) / sum(exposures) AS share_rate,
       sum(follows) / sum(exposures) AS follow_rate,
       sum(negative) / sum(exposures) AS negative_rate,
       avg(creators) AS mean_distinct_creators_per_user,
       sum(credited_exposures) / sum(exposures) AS creator_coverage
FROM user_day GROUP BY day, is_rand ORDER BY day, is_rand;
