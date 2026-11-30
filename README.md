# Short-form video product intelligence

**Can a discovery feed help people find videos worth watching while preserving relevance?** This independent product data science project uses 2,622,668 real Kuaishou exposures from KuaiRand-Pure to investigate that question and design a user-level experiment.

In two comparable weeks of standard recommendations, completion rose from **13.79% to 14.07%**. Changes in the mix of feed surfaces accounted for **+0.35 percentage points**, while changes within surfaces contributed **−0.06 points**. The largest surface gained exposure share even as its own completion rate fell. A product manager seeing the aggregate alone could easily miss that difference. [Read the decision memo](reports/executive_summary.md)

![Weekly completion change and its surface-mix and within-surface contributions](figures/completion_change.svg)

## Explore the case

| Product question | Evidence |
| --- | --- |
| Are users finding worthwhile videos? | [Metric contracts](reports/metric_dictionary.md), [weekly KPIs](reports/tables/weekly.csv), [user and duration segments](reports/tables/segments.csv) |
| What explains the completion change? | [Surface contribution SQL](sql/root_cause.sql) and [estimates](reports/tables/decomposition.csv) |
| How should we test discovery? | [Experiment design, sample size and launch criteria](reports/experiment_design.md) |
| What can random exposure identify? | [Causal diagram and identification argument](reports/causal_design.md) |
| Can a skip be predicted before exposure? | [Holdout model comparison](reports/tables/models.csv) and [calibration](reports/tables/calibration.csv) |
| Which metric changes deserve attention? | [Walk-forward monitoring SQL](sql/monitor.sql) and [alerts](reports/tables/monitor.csv) |

[Work through the analysis notebook](notebooks/product_investigation.ipynb) · [Practice the interview case](reports/interview.md)

## Run locally

Tested with Python 3.12. Run from the repository root. In a fresh environment on Windows:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run dashboard/app.py
```

On macOS or Linux, use `python3 -m venv .venv` and `.venv/bin/python`. The dashboard reads the included aggregate tables and runs without downloading the raw records. On the prepared Windows machine, `.\run_dashboard.ps1` also locates the project dependencies.

To rebuild the aggregate evidence, use the same environment's Python:

```sh
python -m src.prepare
python -m src.analyze
python -m src.predict
python -m unittest discover -s tests
```

For an existing download, use `python -m src.prepare --archive PATH/KuaiRand-Pure.tar.gz`. Preparation checks the publisher's MD5, extracts named files, validates key uniqueness in feature tables and reconciles source totals inside a DuckDB transaction. The SQL reads the three exposure logs and joins basic metadata as needed. Raw files and the database are excluded from Git. [Data provenance](data/README.md)

## Reading the evidence

- Daily metrics use source-specific observed users. Two-week comparisons use the same weekdays and collection regime. The study documents repeated candidate keys, invalid playback and differences from the supplied long-view flag.
- A random draw of one video offers a narrower intervention than a persistent change to a user's feed. The causal analysis states the population, outcome, assumptions and clustered uncertainty. The A/B simulator uses hypothetical user counts.
- The skip benchmark trains on a reproducible sample of 100,000 earlier standard exposures and evaluates every valid standard exposure in the final week. Inputs are feed surface, request hour and catalogued duration. Missing duration has a zero sentinel on the transformed scale. Current playback, future user aggregates and the publisher's month-wide performance features are excluded. Average precision summarizes the precision–recall curve, and Brier score and binned reliability assess probability quality. Threshold-dependent metrics use 0.5.
- The one-day-ahead monitor learns from the preceding seven days of a single exposure source and collection regime. Its three-standard-deviation limits are investigation heuristics.

## Source

Gao et al., *KuaiRand: An Unbiased Sequential Recommendation Dataset with Randomly Exposed Videos*, CIKM 2022. The study is an independent portfolio analysis using Kuaishou data. [Dataset](https://kuairand.com/) · [Paper](https://doi.org/10.1145/3511808.3557624)
