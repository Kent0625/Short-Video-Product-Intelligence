SELECT regexp_extract(filename, '([^/\\\\]+)$', 1) AS file_name, is_rand,
    count(*) AS rows, count(DISTINCT user_id) AS users, count(DISTINCT video_id) AS videos,
    min(day) AS first_day, max(day) AS last_day,
    count(*) FILTER (WHERE user_id IS NULL OR video_id IS NULL OR day IS NULL) AS missing_keys,
    count(*) FILTER (WHERE u.user_id IS NULL) AS missing_user_feature,
    count(*) FILTER (WHERE v.video_id IS NULL OR v.author_id IS NULL) AS missing_author,
    count(*) FILTER (WHERE meaningful IS NULL) AS invalid_playback,
    count(*) FILTER (WHERE play_time_ms=0) AS zero_play,
    count(*) FILTER (WHERE play_time_ms>duration_ms AND meaningful IS NOT NULL) AS beyond_duration,
    count(*) FILTER (WHERE meaningful IS DISTINCT FROM long_view AND meaningful IS NOT NULL) AS long_view_disagreements,
    count(*)-count(DISTINCT (p.user_id,p.video_id,time_ms,tab)) AS repeated_event_keys
FROM playback p LEFT JOIN videos v USING(video_id) LEFT JOIN users u USING(user_id)
GROUP BY file_name, is_rand ORDER BY first_day, is_rand;
