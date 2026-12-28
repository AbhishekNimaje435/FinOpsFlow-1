"""
daily_active_users.csv ko DuckDB table mein load karta hai.
Input : data/raw/daily_active_users.csv
Output: main.daily_active_users table (data/finops.duckdb mein)
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = (ROOT / "data" / "raw" / "daily_active_users.csv").as_posix()
DB_PATH = ROOT / "data" / "finops.duckdb"


def main():
    con = duckdb.connect(str(DB_PATH))

    con.execute(f"""
        CREATE OR REPLACE TABLE daily_active_users AS
        SELECT
            CAST(charge_date AS DATE) AS charge_date,
            plan_tier,
            active_users
        FROM read_csv_auto('{CSV_PATH}')
    """)

    total = con.execute("SELECT COUNT(*) FROM daily_active_users").fetchone()[0]
    per_tier = con.execute("""
        SELECT plan_tier, COUNT(*) AS days, SUM(active_users) AS user_days
        FROM daily_active_users
        GROUP BY plan_tier
        ORDER BY plan_tier
    """).fetchall()

    print(f"daily_active_users rows: {total:,}")
    for tier, days, user_days in per_tier:
        print(f"  {tier:<11} days={days}  user_days={user_days:,}")

    con.close()


if __name__ == "__main__":
    main()