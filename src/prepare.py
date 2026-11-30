"""Prepare the official release. Run from any directory via python -m src.prepare."""
import argparse
import hashlib
import shutil
import tarfile
import tempfile
import urllib.request
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
DB = ROOT / "data/kuairand.duckdb"
URL = "https://zenodo.org/records/10439422/files/KuaiRand-Pure.tar.gz"
MD5 = "0820331067a3784d9691136f772b35a7"
LOGS = [
    "log_standard_4_08_to_4_21_pure.csv",
    "log_standard_4_22_to_5_08_pure.csv",
    "log_random_4_22_to_5_08_pure.csv",
]


def extract(archive):
    with archive.open("rb") as source:
        if hashlib.file_digest(source, "md5").hexdigest() != MD5:
            raise ValueError("Archive checksum differs from the official Pure release")
    with tarfile.open(archive, "r:gz") as bundle:
        for name in [*LOGS, "video_features_basic_pure.csv", "user_features_pure.csv", "LICENSE"]:
            prefix = "KuaiRand-Pure/" if name == "LICENSE" else "KuaiRand-Pure/data/"
            with bundle.extractfile(prefix + name) as source, (RAW / name).open("wb") as dest:
                shutil.copyfileobj(source, dest)


def prepare(archive):
    RAW.mkdir(parents=True, exist_ok=True)
    if archive is None:
        archive = RAW / "KuaiRand-Pure.tar.gz"
        if not archive.exists():
            with tempfile.NamedTemporaryFile(dir=RAW, delete=False) as tmp:
                partial = Path(tmp.name)
            try:
                urllib.request.urlretrieve(URL, partial)
                extract(partial)
                partial.replace(archive)
            finally:
                partial.unlink(missing_ok=True)
        else:
            extract(archive)
    else:
        extract(archive)
    with duckdb.connect(str(DB)) as db:
        db.begin()
        db.execute("CREATE OR REPLACE TABLE raw_log AS SELECT *, strptime(date::VARCHAR, '%Y%m%d')::DATE AS day FROM read_csv_auto(?, filename=true)", [[str(RAW / f) for f in LOGS]])
        db.execute("CREATE OR REPLACE TABLE videos AS SELECT video_id, author_id, video_duration, video_type FROM read_csv_auto(?)", [str(RAW / "video_features_basic_pure.csv")])
        db.execute("CREATE OR REPLACE TABLE users AS SELECT user_id, user_active_degree FROM read_csv_auto(?)", [str(RAW / "user_features_pure.csv")])
        db.execute((ROOT / "sql/playback.sql").read_text())
        counts = db.sql("SELECT is_rand, count(*) FROM raw_log GROUP BY 1 ORDER BY 1").fetchall()
        if counts != [(0, 1436609), (1, 1186059)]:
            raise ValueError(f"Unexpected exposure-source counts {counts}")
        for table, key in [("users", "user_id"), ("videos", "video_id")]:
            if db.sql(f"SELECT count(*) - count(DISTINCT {key}) FROM {table}").fetchone()[0]:
                raise ValueError(f"Duplicate or missing {key} in {table}")
        db.commit()
    print(f"Loaded {sum(n for _, n in counts):,} exposures into {DB}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path)
    prepare(parser.parse_args().archive)
