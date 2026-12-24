"""
FOCUS normalization ka audit karta hai.
Check karta hai: schema, EC2 vs Azure VM mapping, aur unmapped rows.
Input : data/parquet/focus_billing.parquet
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
FOCUS_PATH = (ROOT / "data" / "parquet" / "focus_billing.parquet").as_posix()


def check_schema(con):
    print("=== 1. Schema ===")
    schema = con.execute(
        f"DESCRIBE SELECT * FROM read_parquet('{FOCUS_PATH}')"
    ).fetchall()
    for col in schema:
        print(f"  {col[0]:<20} {col[1]}")
    return len(schema)


def check_mapping(con):
    print("\n=== 2. EC2 vs Azure VM: same ServiceCategory ===")
    rows = con.execute(f"""
        SELECT
            ProviderName,
            ServiceName,
            ServiceCategory,
            COUNT(*)                     AS rows,
            ROUND(AVG(EffectiveCost), 4) AS avg_effective_cost
        FROM read_parquet('{FOCUS_PATH}')
        WHERE ServiceName IN ('AmazonEC2', 'Virtual Machines')
        GROUP BY ProviderName, ServiceName, ServiceCategory
        ORDER BY ProviderName
    """).fetchall()

    print(f"  {'Provider':<10}{'Service':<20}{'Category':<12}{'Rows':>12}{'Avg cost':>12}")
    for provider, service, category, count, avg in rows:
        print(f"  {provider:<10}{service:<20}{category:<12}{count:>12,}{avg:>12}")

    return rows


def check_unmapped(con):
    print("\n=== 3. Unmapped rows (ServiceCategory NULL) ===")
    unmapped = con.execute(f"""
        SELECT COUNT(*) FROM read_parquet('{FOCUS_PATH}')
        WHERE ServiceCategory IS NULL
    """).fetchone()[0]
    print(f"  Unmapped rows: {unmapped}")
    return unmapped


def main():
    con = duckdb.connect()

    col_count = check_schema(con)
    mapping = check_mapping(con)
    unmapped = check_unmapped(con)

    print("\n=== RESULT ===")
    categories = {row[2] for row in mapping}
    providers = {row[0] for row in mapping}
    checks = {
        "Schema has 10 columns": col_count == 10,
        "AWS EC2 and Azure VM both found": providers == {"AWS", "Azure"},
        "All mapped to Compute": categories == {"Compute"},
        "Zero unmapped rows": unmapped == 0,
    }
    for label, ok in checks.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}")

    con.close()


if __name__ == "__main__":
    main()