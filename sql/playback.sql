CREATE OR REPLACE VIEW playback AS
SELECT *,
    CASE WHEN play_time_ms >= 0 AND duration_ms > 0 THEN
        (play_time_ms >= least(duration_ms, 18000))::INTEGER END AS meaningful,
    CASE WHEN play_time_ms >= 0 AND duration_ms > 0 THEN
        (play_time_ms >= duration_ms)::INTEGER END AS completed,
    CASE WHEN play_time_ms >= 0 AND duration_ms > 0 THEN
        (play_time_ms < least(duration_ms, 3000))::INTEGER END AS quick_skip
FROM raw_log;
