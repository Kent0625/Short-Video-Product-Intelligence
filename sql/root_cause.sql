-- Two full Monday-Sunday weeks within the intervention window, standard logs only.
WITH counts AS (
    SELECT tab,
        count(*) FILTER (WHERE day < DATE '2022-05-02') AS n_a,
        count(*) FILTER (WHERE day >= DATE '2022-05-02') AS n_b,
        avg(completed) FILTER (WHERE day < DATE '2022-05-02') AS rate_a,
        avg(completed) FILTER (WHERE day >= DATE '2022-05-02') AS rate_b
    FROM playback
    WHERE is_rand = 0 AND completed IS NOT NULL AND day BETWEEN DATE '2022-04-25' AND DATE '2022-05-08'
    GROUP BY tab
), weights AS (
    SELECT *, n_a / sum(n_a) OVER () AS w_a, n_b / sum(n_b) OVER () AS w_b FROM counts
)
SELECT tab, n_a, n_b, rate_a, rate_b, w_a, w_b,
    CASE WHEN n_a*n_b > 0 THEN 100*(w_a+w_b)/2*(rate_b-rate_a) ELSE 0 END AS within_pp,
    CASE WHEN n_a*n_b > 0 THEN 100*(rate_a+rate_b)/2*(w_b-w_a)
         ELSE 100*(w_b*coalesce(rate_b,0)-w_a*coalesce(rate_a,0)) END AS mix_pp
FROM weights ORDER BY tab;
