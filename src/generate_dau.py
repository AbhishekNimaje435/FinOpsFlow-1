"""
Synthetic Daily Active Users (DAU) data generate karta hai, plan tier ke hisaab se.
pandas ka use nahi karta, sirf numpy, csv aur duckdb.
Output:
  data/raw/daily_active_users.csv
  DuckDB table: main.daily_active_users (data/finops.duckdb mein)
"""
import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np

SEED = 7
START = date(2026, 1, 1)
N_DAYS = 90  # cost data ki range se match karta hai

# Tier ke base daily active users
TIERS = {
    "Free": 40_000,
    "Premium": 6_000,
    "Enterprise": 800,
}

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CSV_PATH = RAW_DIR / "daily_active_users.csv"

rng = np.random.default_rng(SEED)


def generate_rows():
    growth = np.linspace(1.0, 1.15, N_DAYS)  # quarter mein ~15% growth
    rows = []
    for tier, base in TIERS.items():
        noise = rng.normal(1.0, 0.04, N_DAYS)  # roz ka random variation
        for i in range(N_DAYS):
            day = START + timedelta(days=i)
            weekend = 0.85 if day.weekday() >= 5 else 1.0
            users = int(round(base * growth[i] * weekend * noise[i]))
            rows.append((day.isoformat(), tier, users))
    return rows


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rows = generate_rows()

    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["charge_date", "plan_tier", "active_users"])
        writer.writerows(rows)

    print(f"DAU rows: {len(rows):,} -> {CSV_PATH}")
    for r in rows[:6]:
        print(" ", r)


if __name__ == "__main__":
    main()