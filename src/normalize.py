"""
AWS CUR aur Azure billing data ko FOCUS-style schema mein convert karta hai,
phir dono ko ek focus_billing.parquet file mein combine karta hai.
Input : data/parquet/aws_cur.parquet, data/parquet/azure_billing.parquet
Output: data/parquet/focus_aws.parquet, focus_azure.parquet, focus_billing.parquet
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
PARQUET_DIR = ROOT / "data" / "parquet"
AWS_IN = (PARQUET_DIR / "aws_cur.parquet").as_posix()
AZURE_IN = (PARQUET_DIR / "azure_billing.parquet").as_posix()
AWS_OUT = (PARQUET_DIR / "focus_aws.parquet").as_posix()
AZURE_OUT = (PARQUET_DIR / "focus_azure.parquet").as_posix()
COMBINED_OUT = (PARQUET_DIR / "focus_billing.parquet").as_posix()

AWS_TO_FOCUS_SQL = f"""
SELECT
    'AWS'                                    AS ProviderName,
    CAST("lineItem/UsageStartDate" AS TIMESTAMP) AS ChargePeriodStart,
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

AZURE_TO_FOCUS_SQL = f"""
SELECT
    'Azure'                                  AS ProviderName,
    "Date"                                   AS ChargePeriodStart,
    "SubscriptionGuid"                       AS SubAccountId,
    "ServiceName"                            AS ServiceName,
    CASE
        WHEN "ServiceName" IN ('Virtual Machines', 'Functions') THEN 'Compute'
        WHEN "ServiceName" = 'Storage'                          THEN 'Storage'
        WHEN "ServiceName" = 'SQL Database'                     THEN 'Databases'
    END                                      AS ServiceCategory,
    "ResourceLocation"                       AS RegionName,
    "Cost"                                   AS BilledCost,
    "Cost"                                   AS EffectiveCost,
    "BillingCurrency"                        AS BillingCurrency,
    "Tags"                                   AS Tags
FROM read_parquet('{AZURE_IN}')
"""


def write_and_check(con, sql, out_path, label):
    con.execute(f"COPY ({sql}) TO '{out_path}' (FORMAT PARQUET)")

    total = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{out_path}')"
    ).fetchone()[0]
    unmapped = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{out_path}') WHERE ServiceCategory IS NULL"
    ).fetchone()[0]

    print(f"{label} FOCUS rows: {total:,} -> {out_path}")
    print(f"{label} unmapped ServiceCategory rows: {unmapped}")

    print(f"{label} sample rows:")
    for row in con.execute(
        f"SELECT * FROM read_parquet('{out_path}') LIMIT 2"
    ).fetchall():
        print(" ", row)
    print()


def combine_focus(con):
    con.execute(f"""
        COPY (
            SELECT * FROM read_parquet('{AWS_OUT}')
            UNION ALL
            SELECT * FROM read_parquet('{AZURE_OUT}')
        ) TO '{COMBINED_OUT}' (FORMAT PARQUET)
    """)

    total = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{COMBINED_OUT}')"
    ).fetchone()[0]
    per_provider = con.execute(f"""
        SELECT ProviderName, COUNT(*) AS rows
        FROM read_parquet('{COMBINED_OUT}')
        GROUP BY ProviderName
        ORDER BY ProviderName
    """).fetchall()

    print(f"combined focus_billing rows: {total:,} -> {COMBINED_OUT}")
    for provider, rows in per_provider:
        print(f"  {provider}: {rows:,} rows")


def main():
    PARQUET_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()

    write_and_check(con, AWS_TO_FOCUS_SQL, AWS_OUT, "AWS")
    write_and_check(con, AZURE_TO_FOCUS_SQL, AZURE_OUT, "Azure")
    combine_focus(con)

    con.close()


if __name__ == "__main__":
    main()