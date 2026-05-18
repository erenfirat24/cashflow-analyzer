"""Generate a synthetic transactions CSV for testing the cashflow analyzer.

Uses only the standard library so it can run without any deps.
Run from the project root:

    python examples/generate_sample.py
"""
from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path


random.seed(42)

START = date(2024, 7, 1)
END = date(2024, 12, 31)

# (description, category, (lo, hi) amount range, daily probability)
INFLOWS = [
    ("Customer payment - Acme Ltd", "Revenue", (5_000, 8_000), 0.20),
    ("Customer payment - Beta Co", "Revenue", (3_000, 5_000), 0.15),
    ("Customer payment - Gamma Inc", "Revenue", (8_000, 12_000), 0.08),
    ("Refund - cancelled service", "Refund", (50, 200), 0.04),
    ("Interest income", "Interest", (100, 400), 0.05),
]
OUTFLOWS_VARIABLE = [
    ("Card spend - Marketing ads", "Marketing", (500, 2_000), 0.20),
    ("Travel expenses", "Travel", (200, 800), 0.10),
    ("Office supplies", "Office", (50, 250), 0.08),
    ("Subscription - Notion", "Software", (50, 150), 0.05),
    ("Subscription - Slack", "Software", (80, 200), 0.05),
]


def month_end(d: date) -> date:
    return (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def next_month(d: date) -> date:
    return (d.replace(day=28) + timedelta(days=4)).replace(day=1)


def main() -> None:
    rows: list[dict] = []

    # Daily probabilistic transactions
    d = START
    while d <= END:
        for desc, cat, (lo, hi), p in INFLOWS:
            if random.random() < p:
                rows.append({
                    "date": d.isoformat(),
                    "amount": round(random.uniform(lo, hi), 2),
                    "category": cat,
                    "description": desc,
                })
        for desc, cat, (lo, hi), p in OUTFLOWS_VARIABLE:
            if random.random() < p:
                rows.append({
                    "date": d.isoformat(),
                    "amount": -round(random.uniform(lo, hi), 2),
                    "category": cat,
                    "description": desc,
                })
        d += timedelta(days=1)

    # Monthly fixed outflows
    d = START
    while d <= END:
        last = month_end(d)
        rows.append({
            "date": last.isoformat(),
            "amount": -round(random.uniform(9_500, 10_500), 2),
            "category": "Payroll",
            "description": f"Payroll - {last.strftime('%B %Y')}",
        })
        rows.append({
            "date": d.replace(day=1).isoformat(),
            "amount": -round(random.uniform(2_800, 3_200), 2),
            "category": "Rent",
            "description": "Office rent",
        })
        rows.append({
            "date": d.replace(day=15).isoformat(),
            "amount": -round(random.uniform(300, 500), 2),
            "category": "Software",
            "description": "AWS hosting",
        })
        rows.append({
            "date": d.replace(day=20).isoformat(),
            "amount": -round(random.uniform(200, 400), 2),
            "category": "Software",
            "description": "Stripe processing fees",
        })
        d = next_month(d)

    # Quarterly VAT
    for vat_d in [date(2024, 7, 31), date(2024, 10, 31)]:
        rows.append({
            "date": vat_d.isoformat(),
            "amount": -round(random.uniform(3_000, 5_000), 2),
            "category": "Tax",
            "description": "VAT payment - HMRC",
        })

    rows.sort(key=lambda r: (r["date"], -r["amount"]))

    out_path = Path(__file__).parent / "sample_transactions.csv"
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["date", "amount", "category", "description"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} transactions -> {out_path}")


if __name__ == "__main__":
    main()
