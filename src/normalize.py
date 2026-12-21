"""
AWS CUR data ko FOCUS-style schema mein convert karta hai.
Input : data/parquet/aws_cur.parquet
Output: data/parquet/focus_aws.parquet
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
PARQUET_DIR = ROOT / "data" / "parquet"
AWS_IN = (PARQUET_DIR / "aws_cur.parquet").as_posix()
AWS_OUT = (PARQUET_DIR / "focus_aws.parquet").as_posix()

AWS_TO_FOCUS_SQL = f"""
SELECT
    'AWS'                                    AS ProviderName,
    "lineItem/UsageStartDate"                AS ChargePeriodStart,
    "lineItem/UsageAccountId"                AS SubAccountId,
    "lineItem/ProductCode"                   AS ServiceName,
    CASE
        WHEN "lineItem/ProductCode" IN ('AmazonEC2', 'AWSLambda') THEN 'Compute'
        WHEN "lineItem/ProductCode" = 'AmazonS3'                  THEN 'Storage'
        WHEN "lineItem/ProductCode" = 'AmazonRDS'                 THEN 'Databases'
    END                                      AS ServiceCategory,
    "product/region"                         AS RegionName,
    "lineItem/UnblendedCost"                 AS BilledCost,
    "lineItem/UnblendedCost"                 AS EffectiveCost,
    'USD'                                    AS BillingCurrency,
    "resourceTags/user:team"                 AS Tags
FROM read_parquet('{AWS_IN}')
"""


def main():
    PARQUET_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()

    con.execute(f"COPY ({AWS_TO_FOCUS_SQL}) TO '{AWS_OUT}' (FORMAT PARQUET)")

    total = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{AWS_OUT}')"
    ).fetchone()[0]
    unmapped = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{AWS_OUT}') WHERE ServiceCategory IS NULL"
    ).fetchone()[0]

    print(f"FOCUS AWS rows: {total:,} -> {AWS_OUT}")
    print(f"Unmapped ServiceCategory rows: {unmapped}")

    print("\nSample rows:")
    for row in con.execute(
        f"SELECT * FROM read_parquet('{AWS_OUT}') LIMIT 3"
    ).fetchall():
        print(" ", row)

    con.close()


if __name__ == "__main__":
    main()