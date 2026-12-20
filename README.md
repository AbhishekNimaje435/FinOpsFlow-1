# FinOpsFlow

Cloud cost intelligence project: AWS and Azure billing normalization, dbt models, unit economics, and anomaly detection.

---

## Week 1: Data generation, Parquet, and DuckDB

### Scope

- Synthetic AWS CUR and Azure billing data generator (CSV)
- CSV to Parquet conversion with snappy compression
- Load Parquet data into DuckDB
- Monthly SUM benchmark on 10M rows per cloud

### How to run

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python src\generate_data.py   # writes data/raw/aws_cur.csv and azure_billing.csv
python src\ingest.py          # writes data/parquet/*.parquet
python src\olap.py            # loads DuckDB, runs monthly SUM, prints benchmark
```

Row counts are set by `N_AWS_ROWS` and `N_AZURE_ROWS` in `src/generate_data.py`. Keep them at `200_000` for quick tests. Use `10_000_000` for the benchmark.

### Results (10M rows per cloud, local laptop)

| Query (monthly SUM by service) | Best time | Target |
|---|---|---|
| AWS CUR | 0.273 sec | under 1 sec (met) |
| Azure billing | 0.045 sec | under 1 sec (met) |

Parquet compression:

| Dataset | CSV | Parquet |
|---|---|---|
| AWS CUR | 778 MB | 174 MB |
| Azure billing | 639 MB | 96 MB |

Notes:
- Best of 3 warm runs is reported. First AWS run was 0.41 sec.
- AWS `UsageStartDate` is stored as TIMESTAMP in Parquet. Earlier, the query cast it on every run and took 1.19 sec. Removing the per-row cast brought it to 0.27 sec.
- Benchmarks were run on one laptop, so numbers will vary on other machines.

### Project structure (Week 1)

```
finopsflow-v2/
├── src/
│   ├── generate_data.py   # mock AWS CUR and Azure billing generator
│   ├── ingest.py          # CSV to Parquet (snappy)
│   └── olap.py            # DuckDB load and monthly SUM benchmark
├── data/                  # gitignored: raw CSV, Parquet, finops.duckdb
├── docs/                  # documentation (Week 2 onward)
├── requirements.txt
└── README.md
```

### What I learned

- Parquet cuts billing file size by about 75 to 85 percent compared with CSV
- A type cast inside every query can cost more than the aggregation itself at this scale
- Benchmark numbers depend on the machine, so report the setup along with the result

---

## Upcoming: Week 2 (FOCUS normalization and dbt)

- Map AWS and Azure columns to a common FOCUS-style schema
- Normalization audit for EC2 and Azure VM
- dbt models and tests