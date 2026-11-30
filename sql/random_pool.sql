-- Immediate like response under two uniform item-subpool draws among random insertions.
-- Variance uses sums of user-cluster influence contributions to the two ratio means.
WITH eligible AS (
    SELECT user_id, is_like, video_duration <= 15000 AS short
    FROM raw_log JOIN videos USING(video_id)
    WHERE is_rand=1 AND video_duration>0 AND video_duration<=30000
), clusters AS (
    SELECT user_id, count(*) FILTER (WHERE short) AS ns, count(*) FILTER (WHERE NOT short) AS nm,
        count(*) FILTER (WHERE short AND is_like=1) AS ys,
        count(*) FILTER (WHERE NOT short AND is_like=1) AS ym
    FROM eligible GROUP BY user_id
), overall AS (
    SELECT sum(ns) AS short_n, sum(nm) AS medium_n,
        sum(ys)/sum(ns) AS short_rate, sum(ym)/sum(nm) AS medium_rate FROM clusters
)
SELECT count(*) AS users, short_n::BIGINT AS short_n, medium_n::BIGINT AS medium_n,
    short_rate, medium_rate, short_rate-medium_rate AS difference,
    sqrt(count(*)/(count(*)-1)*sum(pow((ys-short_rate*ns)/short_n -
                                        (ym-medium_rate*nm)/medium_n,2))) AS cluster_se
FROM clusters CROSS JOIN overall GROUP BY short_n, medium_n, short_rate, medium_rate;
