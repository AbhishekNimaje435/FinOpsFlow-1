## Week 1 Benchmark (10M rows per cloud, local laptop)

| Query (monthly SUM by service) | Best time |
|---|---|
| AWS CUR | 1.134 sec |
| Azure billing | 0.813 sec |

Parquet compression: AWS CSV 778 MB to Parquet 174 MB, Azure CSV 639 MB to Parquet 96 MB.

Note: AWS query target (under 1 sec) is not met on this machine. The UsageStartDate column is cast to TIMESTAMP inside every query, which is a likely reason. Storing it as TIMESTAMP in Parquet is a planned optimization.
