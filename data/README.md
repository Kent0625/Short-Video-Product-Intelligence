# Data provenance

Gao et al. released KuaiRand in 2022. This project uses the Pure version, which filters both historical and intervention logs to candidate-pool videos. The data come from Kuaishou. [Dataset and field dictionary](https://kuairand.com/) · [Paper](https://doi.org/10.1145/3511808.3557624) · [Zenodo archive](https://zenodo.org/records/10439422)

Use `python -m src.prepare` from the repository root to download and validate the archive. Use `--archive PATH` to reuse a local download. Raw data, the publisher's license and the local DuckDB database live under this directory. Only aggregate results belong in the portfolio.

The historical standard log covers April 8–21, 2022. Standard and random logs coexist from April 22 through May 8. The percentage of random rows in Pure reflects candidate-pool filtering. The intervention was a random item insertion into a feed slot. Users were selected for the released sample. A comparison of all rows across source files has neither a shared calendar window nor balanced exposure opportunities.
