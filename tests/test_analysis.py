import unittest
from pathlib import Path

import duckdb
from src.experiments import compare, users_per_arm

ROOT = Path(__file__).resolve().parents[1]


class AnalysisTests(unittest.TestCase):
    def test_experiment_example(self):
        result = compare(5000, 2000, 5000, 2100)
        self.assertAlmostEqual(result["difference"], .02)
        self.assertGreater(result["lower"], 0)
        self.assertLess(result["p"], .05)
        self.assertEqual(result["srm_p"], 1)
        self.assertTrue(9000 < users_per_arm(.40, .42) < 10000)

    def test_invalid_trial_counts(self):
        with self.assertRaises(ValueError):
            compare(12, 13, 10, 2)

    def test_view_thresholds(self):
        with duckdb.connect() as db:
            db.execute("""CREATE TABLE raw_log AS SELECT * FROM (VALUES
                (1,2000,2000), (2,0,2000), (3,18000,24000), (4,100,0),
                (5,-1,3000)) t(user_id,play_time_ms,duration_ms)""")
            db.execute((ROOT / "sql/playback.sql").read_text())
            rows = db.sql("SELECT meaningful, completed, quick_skip FROM playback ORDER BY user_id").fetchall()
            self.assertEqual(rows, [(1,1,0), (0,0,1), (1,0,0), (None,)*3, (None,)*3])
