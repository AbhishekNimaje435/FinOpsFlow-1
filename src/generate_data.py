"""
Mock AWS Cost and Usage Report (CUR) data generate karta hai.
Output: data/raw/aws_cur.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
START_DATE = "2026-01-01"
N_DAYS = 90

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"

rng = np.random.default_rng(SEED)

# Service naam: (min cost, max cost) per line item, USD mein
AWS_SERVICES = {
    "AmazonEC2": (0.05, 2.50),
    "AmazonS3": (0.001, 0.20),
    "AmazonRDS": (0.10, 3.00),
    "AWSLambda": (0.0001, 0.05),
}
AWS_ACCOUNTS = ["111111111111", "222222222222", "333333333333"]
AWS_REGIONS = ["us-east-1", "ap-south-1", "eu-west-1"]
TEAMS = ["checkout", "search", "analytics", "platform"]


def random_dates(n: int) -> pd.Series:
    offsets = rng.integers(0, N_DAYS, size=n)
    return pd.Timestamp(START_DATE) + pd.to_timedelta(offsets, unit="D")


def generate_aws(n: int) -> pd.DataFrame:
    services = rng.choice(list(AWS_SERVICES), size=n)
    lows = np.array([AWS_SERVICES[s][0] for s in services])
    highs = np.array([AWS_SERVICES[s][1] for s in services])

    unblended = rng.uniform(lows, highs)
    blended = unblended * rng.uniform(0.95, 1.05, size=n)

    return pd.DataFrame({
        "lineItem/UsageStartDate": random_dates(n).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "lineItem/UsageAccountId": rng.choice(AWS_ACCOUNTS, size=n),
        "lineItem/ProductCode": services,
        "lineItem/UnblendedCost": unblended.round(6),
        "lineItem/BlendedCost": blended.round(6),
        "product/region": rng.choice(AWS_REGIONS, size=n),
        "resourceTags/user:team": rng.choice(TEAMS, size=n),
    })


def main(n_rows: int = 200_000):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_aws(n_rows)
    out_path = RAW_DIR / "aws_cur.csv"
    df.to_csv(out_path, index=False)
    print(f"AWS rows: {len(df):,} -> {out_path}")


if __name__ == "__main__":
    main()