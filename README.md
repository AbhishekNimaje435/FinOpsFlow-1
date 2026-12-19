## Week 1 Benchmark (10M rows per cloud, local laptop)

| Query (monthly SUM by service) | Best time | Target |
|---|---|---|
| AWS CUR | 0.273 sec | under 1 sec (met) |
| Azure billing | 0.045 sec | under 1 sec (met) |

Parquet compression: AWS CSV 778 MB to Parquet 174 MB, Azure CSV 639 MB to Parquet 96 MB.

Notes:
- Best of 3 warm runs is reported. First AWS run was 0.41 sec.
- Earlier, AWS took 1.19 sec because UsageStartDate was cast to TIMESTAMP inside every query. Storing it as TIMESTAMP in Parquet removed that per-row cast, and the query time dropped to 0.27 sec.
- Benchmarks run on a local laptop, so numbers will vary on other machines.