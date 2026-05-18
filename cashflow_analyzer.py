"""
Cash Flow Analyzer
------------------
Aggregates a stream of transactions into period summaries (daily / monthly),
inflow / outflow breakdowns by category, and a running balance — then
produces a multi-panel matplotlib dashboard plus a set of summary CSVs.

Inspired by my Investment Analysis internship at E2Exchange (London, 2025),
where I built Excel cash-flow models and stakeholder dashboards on
transactional data.

Author: Mahmut Eren Firat
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd


REQUIRED_COLUMNS = {"date", "amount", "category"}


def load_transactions(path: Path) -> pd.DataFrame:
    """Load and validate a transactions CSV.

    Required columns:
        date     — YYYY-MM-DD
        amount   — signed; positive for inflows, negative for outflows
        category — string label for grouping

    Optional column:
        description — human-readable detail
    """
    df = pd.read_csv(path, parse_dates=["date"])

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    df["amount"] = pd.to_numeric(df["amount"], errors="raise")
    df = df.sort_values("date").reset_index(drop=True)
    return df


def summarise(df: pd.DataFrame) -> dict:
    """Compute high-level summary metrics over the full period."""
    inflows = df.loc[df["amount"] > 0, "amount"].sum()
    outflows = df.loc[df["amount"] < 0, "amount"].sum()  # negative
    net = inflows + outflows
    days = max((df["date"].max() - df["date"].min()).days, 1)
    return {
        "transactions": len(df),
        "start_date": df["date"].min().date().isoformat(),
        "end_date": df["date"].max().date().isoformat(),
        "total_inflows": inflows,
        "total_outflows": outflows,
        "net_cashflow": net,
        "average_daily_net": net / days,
    }


def by_period(df: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Aggregate transactions by period (e.g. 'D' daily, 'ME' month-end)."""
    g = df.set_index("date").groupby(pd.Grouper(freq=freq))
    out = pd.DataFrame({
        "inflows": g["amount"].apply(lambda s: s[s > 0].sum()),
        "outflows": g["amount"].apply(lambda s: s[s < 0].sum()),
    })
    out["net"] = out["inflows"] + out["outflows"]
    out["cumulative"] = out["net"].cumsum()
    return out


def by_category(df: pd.DataFrame) -> pd.DataFrame:
    """Split inflows and outflows by category, sorted by net contribution."""
    inflows = df.loc[df["amount"] > 0].groupby("category")["amount"].sum()
    outflows = df.loc[df["amount"] < 0].groupby("category")["amount"].sum()
    cat = pd.DataFrame({"inflows": inflows, "outflows": outflows}).fillna(0)
    cat["net"] = cat["inflows"] + cat["outflows"]
    return cat.sort_values("net", ascending=False)


def build_dashboard(
    daily: pd.DataFrame,
    monthly: pd.DataFrame,
    categories: pd.DataFrame,
    output_path: Path,
) -> None:
    """Render a 4-panel dashboard summarising the cash-flow analysis."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))

    # Panel 1: Daily inflows vs outflows
    ax = axes[0, 0]
    ax.bar(daily.index, daily["inflows"], color="#16a34a", alpha=0.85, label="Inflows")
    ax.bar(daily.index, daily["outflows"], color="#dc2626", alpha=0.85, label="Outflows")
    ax.set_title("Daily Cash Flow")
    ax.set_ylabel("Amount")
    ax.legend(loc="upper left")
    ax.grid(True, alpha=0.3)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))

    # Panel 2: Cumulative balance
    ax = axes[0, 1]
    ax.plot(daily.index, daily["cumulative"], color="#2563eb", linewidth=1.5)
    ax.fill_between(daily.index, 0, daily["cumulative"], color="#2563eb", alpha=0.15)
    ax.axhline(0, color="gray", linewidth=0.6, linestyle="--")
    ax.set_title("Cumulative Balance Over Time")
    ax.set_ylabel("Running Net")
    ax.grid(True, alpha=0.3)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))

    # Panel 3: Monthly net
    ax = axes[1, 0]
    colors = ["#16a34a" if v >= 0 else "#dc2626" for v in monthly["net"]]
    ax.bar(monthly.index.strftime("%b %Y"), monthly["net"], color=colors)
    ax.set_title("Monthly Net Cash Flow")
    ax.set_ylabel("Net")
    ax.grid(True, alpha=0.3, axis="y")
    ax.tick_params(axis="x", rotation=45)

    # Panel 4: Top categories by absolute net size
    ax = axes[1, 1]
    abs_net = categories["net"].abs().sort_values(ascending=True).tail(8)
    cats_sorted = categories.reindex(abs_net.index)
    colors = ["#16a34a" if v >= 0 else "#dc2626" for v in cats_sorted["net"]]
    ax.barh(abs_net.index, cats_sorted["net"], color=colors)
    ax.set_title("Top Categories by Net Contribution")
    ax.set_xlabel("Net Amount")
    ax.grid(True, alpha=0.3, axis="x")

    fig.suptitle("Cash Flow Dashboard", fontsize=15, fontweight="bold", y=1.0)
    fig.tight_layout()
    fig.savefig(output_path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"Dashboard saved to {output_path}")


def print_summary(metrics: dict) -> None:
    """Pretty-print the summary metrics to the terminal."""
    print("\nCash Flow Summary")
    print("-" * 55)
    print(f"  Period:            {metrics['start_date']} to {metrics['end_date']}")
    print(f"  Transactions:      {metrics['transactions']}")
    print(f"  Total inflows:     £{metrics['total_inflows']:>14,.2f}")
    print(f"  Total outflows:    £{metrics['total_outflows']:>14,.2f}")
    print(f"  Net cash flow:     £{metrics['net_cashflow']:>14,.2f}")
    print(f"  Avg daily net:     £{metrics['average_daily_net']:>14,.2f}")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Cash Flow Analyzer")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("examples/sample_transactions.csv"),
        help="Path to transactions CSV (default: examples/sample_transactions.csv)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory to write outputs (default: output/)",
    )
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    df = load_transactions(args.input)
    metrics = summarise(df)
    daily = by_period(df, "D")
    monthly = by_period(df, "ME")
    categories = by_category(df)

    print_summary(metrics)

    build_dashboard(
        daily,
        monthly,
        categories,
        args.output_dir / "cashflow_dashboard.png",
    )

    pd.DataFrame([metrics]).to_csv(args.output_dir / "summary.csv", index=False)
    print(f"Summary saved to {args.output_dir / 'summary.csv'}")

    daily.to_csv(args.output_dir / "daily_aggregated.csv")
    print(f"Daily aggregates saved to {args.output_dir / 'daily_aggregated.csv'}")

    monthly.to_csv(args.output_dir / "monthly_aggregated.csv")
    print(f"Monthly aggregates saved to {args.output_dir / 'monthly_aggregated.csv'}")

    categories.to_csv(args.output_dir / "by_category.csv")
    print(f"Category breakdown saved to {args.output_dir / 'by_category.csv'}")


if __name__ == "__main__":
    main()
