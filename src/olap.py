"""
Parquet files ko DuckDB mein load karta hai, monthly SUM query chalata hai,
aur query ka time benchmark karta hai.
Input : data/parquet/aws_cur.parquet, data/parquet/azure_billing.parquet
Output: data/finops.duckdb
"""
import time
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
PARQUET_DIR = ROOT / "data" / "parquet"
DB_PATH = ROOT / "data" / "finops.duckdb"

RUNS = 3  # same query 3 baar chalegi, pehla run cold start hota hai


AWS_MONTHLY_SQL = """
    SELECT
        DATE_TRUNC('month', CAST("lineItem/UsageStartDate" AS TIMESTAMP)) AS month,
        SUM("lineItem/UnblendedCost") AS total_cost
    FROM aws_cur
    GROUP BY 1
    ORDER BY 1
"""

AZURE_MONTHLY_SQL = """
    SELECT
        DATE_TRUNC('month', CAST("Date" AS DATE)) AS month,
        SUM("Cost") AS total_cost
    FROM azure_billing
    GROUP BY 1
    ORDER BY 1
"""


def load_tables(con):
    aws_path = (PARQUET_DIR / "aws_cur.parquet").as_posix()
    azure_path = (PARQUET_DIR / "azure_billing.parquet").as_posix()

    con.execute(f"""
        CREATE OR REPLACE TABLE aws_cur AS
        SELECT * FROM read_parquet('{aws_path}')
    """)
    con.execute(f"""
        CREATE OR REPLACE TABLE azure_billing AS
        SELECT * FROM read_parquet('{azure_path}')
    """)


def timed(con, sql):
    timings = []
    rows = None
    for _ in range(RUNS):
        start = time.perf_counter()
        rows = con.execute(sql).fetchall()
        timings.append(time.perf_counter() - start)
    return rows, timings


def print_benchmark(label, timings):
    best = min(timings)
    avg = sum(timings) / len(timings)
    print(f"  {label}: best {best:.3f} sec, avg {avg:.3f} sec "
          f"(runs: {', '.join(f'{t:.3f}' for t in timings)})")


def run_monthly_sum(con):
    aws_count = con.execute("SELECT COUNT(*) FROM aws_cur").fetchone()[0]
    azure_count = con.execute("SELECT COUNT(*) FROM azure_billing").fetchone()[0]
    print(f"Rows loaded -> AWS: {aws_count:,}, Azure: {azure_count:,}")

    aws_rows, aws_timings = timed(con, AWS_MONTHLY_SQL)
    azure_rows, azure_timings = timed(con, AZURE_MONTHLY_SQL)

    print("\nAWS monthly total:")
    for month, cost in aws_rows:
        print(f"  {month}  {cost:,.2f}")

    print("\nAzure monthly total:")
    for month, cost in azure_rows:
        print(f"  {month}  {cost:,.2f}")

    print("\nBenchmark (monthly SUM query):")
    print_benchmark("AWS  ", aws_timings)
    print_benchmark("Azure", azure_timings)
    print("  Target: under 1 sec per query")


def main():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_PATH))
    load_tables(con)
    run_monthly_sum(con)
    con.close()
    print(f"\nDuckDB saved: {DB_PATH}")


if __name__ == "__main__":
    main()