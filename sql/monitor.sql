-- Rolling one-day-ahead estimates. Reset the baseline when collection changes.
WITH series AS (
    SELECT *, day >= DATE '2022-04-22' AS later_window FROM daily
), baseline AS (
    SELECT *, count(*) OVER history AS history_days,
        avg(completion_rate) OVER history AS expected,
        stddev_samp(completion_rate) OVER history AS volatility
    FROM series
    WINDOW history AS (PARTITION BY is_rand, later_window ORDER BY day
        RANGE BETWEEN INTERVAL 7 DAY PRECEDING AND INTERVAL 1 DAY PRECEDING)
)
SELECT day, is_rand, completion_rate, expected,
    greatest(0, expected-3*volatility) AS lower_limit,
    least(1, expected+3*volatility) AS upper_limit,
    abs(completion_rate-expected)>3*volatility AS flagged
FROM baseline WHERE history_days=7 ORDER BY day, is_rand;
