-- Restrict to same person, same calendar date and same feed surface with both sources.
WITH cells AS (
    SELECT user_id, day, tab, count(*) FILTER (WHERE is_rand=1) AS n_random,
        count(*) FILTER (WHERE is_rand=0) AS n_standard,
        avg(meaningful) FILTER (WHERE is_rand=1) AS random_rate,
        avg(meaningful) FILTER (WHERE is_rand=0) AS standard_rate
    FROM playback WHERE day BETWEEN DATE '2022-04-22' AND DATE '2022-05-08'
        AND meaningful IS NOT NULL
    GROUP BY user_id, day, tab HAVING n_random > 0 AND n_standard > 0
), paired AS (
    SELECT user_id, count(*) AS cells, sum(n_random) AS random_n, sum(n_standard) AS standard_n,
        avg(random_rate) AS random_rate, avg(standard_rate) AS standard_rate FROM cells GROUP BY user_id
)
SELECT count(*) AS paired_users, sum(cells)::BIGINT AS paired_cells,
       sum(random_n)::BIGINT AS random_n, sum(standard_n)::BIGINT AS standard_n,
       avg(random_rate) AS random_rate, avg(standard_rate) AS standard_rate,
       avg(random_rate-standard_rate) AS difference,
       stddev_samp(random_rate-standard_rate)/sqrt(count(*)) AS user_se
FROM paired;
