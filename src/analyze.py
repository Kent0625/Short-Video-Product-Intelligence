"""Produce shareable aggregate tables; all SQL lives under sql/."""
import duckdb
from src.prepare import DB, ROOT

OUT = ROOT / "reports/tables"


def analyze():
    if not DB.is_file():
        raise SystemExit("Run python -m src.prepare first.")
    OUT.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB), read_only=True) as db:
        for query, name in [("quality","quality"), ("product_metrics","daily"),
                            ("weekly","weekly"), ("segments","segments"), ("cohort_analysis","cohorts"), ("root_cause","decomposition"),
                            ("exposure_bias","matched"), ("random_pool","random_pool"), ("monitor","monitor")]:
            sql = (ROOT / f"sql/{query}.sql").read_text().rstrip(";\n ")
            db.execute(f"CREATE OR REPLACE TEMP TABLE {name} AS {sql}")
            db.table(name).write_csv(str(OUT / f"{name}.csv"), header=True)
        db.sql("""SELECT is_rand, count(*) AS exposures, count(DISTINCT user_id) AS users,
              avg(meaningful) AS meaningful_rate, avg(completed) AS completion_rate,
              avg(quick_skip) AS quick_skip_rate, avg(is_hate) AS negative_rate
              FROM playback WHERE day >= DATE '2022-04-22' GROUP BY 1 ORDER BY 1""").write_csv(
              str(OUT / "same_window.csv"), header=True)
        difference, components = db.sql("""SELECT sum(100*(w_b*coalesce(rate_b,0)-
                w_a*coalesce(rate_a,0))), sum(within_pp+mix_pp) FROM decomposition""").fetchone()
        if abs(difference - components) > 1e-8:
            raise ValueError("Completion decomposition failed to reconcile")
        print(db.table("quality").df().to_string(index=False))
        print(db.table("matched").df().to_string(index=False))
        print(db.sql("SELECT sum(within_pp) AS within_pp, sum(mix_pp) AS mix_pp FROM decomposition").df().to_string(index=False))


if __name__ == "__main__":
    analyze()
