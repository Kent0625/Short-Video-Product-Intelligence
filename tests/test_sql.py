import unittest
from pathlib import Path

import duckdb

SQL = Path(__file__).resolve().parents[1] / "sql"


class QueryTests(unittest.TestCase):
    def test_observed_return_deduplicates_and_censors(self):
        with duckdb.connect() as db:
            db.execute("""CREATE TABLE raw_log AS SELECT user_id, DATE '2022-04-01' + offset_day AS day
                FROM (VALUES (1,0),(1,1),(1,1),(1,7),(2,0),(3,7)) t(user_id,offset_day)""")
            rows = db.sql((SQL/"cohort_analysis.sql").read_text()).fetchall()
            self.assertEqual(rows[0][1:], (2,.5,.5))
            self.assertEqual(rows[-1][1:], (1,None,None))

    def test_mix_can_raise_total_without_any_within_surface_change(self):
        with duckdb.connect() as db:
            db.execute("""CREATE TABLE playback AS SELECT * FROM (VALUES
                (1, DATE '2022-04-25', 0, 1),(2, DATE '2022-04-25', 0, 0),
                (1, DATE '2022-05-02', 0, 1),(1, DATE '2022-05-02', 0, 1),
                (2, DATE '2022-05-02', 0, 0)) t(tab, day, is_rand, completed)""")
            rows = db.sql((SQL/"root_cause.sql").read_text()).df()
            self.assertAlmostEqual(rows.within_pp.sum(), 0)
            self.assertAlmostEqual(rows.mix_pp.sum(), 100 / 6)

    def test_monitor_uses_only_prior_days(self):
        with duckdb.connect() as db:
            db.execute("""CREATE TABLE daily AS SELECT DATE '2022-04-22'+i::INT AS day, 1 AS is_rand,
                CASE WHEN i=7 THEN .9 ELSE .1 END AS completion_rate FROM range(8) t(i)""")
            row = db.sql((SQL/"monitor.sql").read_text()).df().iloc[0]
            self.assertAlmostEqual(row.expected,.1)
            self.assertTrue(row.flagged)
