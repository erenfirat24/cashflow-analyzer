# Cash Flow Analyzer

A small Python tool that turns a stream of business transactions into a clear cash-flow picture: daily and monthly aggregates, inflow / outflow breakdowns by category, a running balance, and a four-panel matplotlib dashboard ready for stakeholder review.

Inspired by my Investment Analysis internship at E2Exchange (London, 2025), where I built Excel cash-flow models and stakeholder dashboards on transactional data.

## What it does

Given a CSV of transactions:

1. Loads and validates the file (required columns: `date`, `amount`, `category`).
2. Aggregates transactions by day and by month — inflows, outflows, net, and cumulative balance.
3. Breaks inflows and outflows out by category, sorted by net contribution.
4. Computes summary metrics: total inflows, total outflows, net cash flow, average daily net.
5. Renders a four-panel dashboard PNG: daily flow, cumulative balance, monthly net, top categories.
6. Writes four CSVs to `output/`: full summary, daily aggregates, monthly aggregates, and category breakdown.

## Quick start

```bash
git clone https://github.com/erenfirat24/cashflow-analyzer.git
cd cashflow-analyzer
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python cashflow_analyzer.py
```

That runs against the included sample dataset (`examples/sample_transactions.csv` — 194 synthetic transactions over July–December 2024) and writes everything to `output/`.

## Example terminal output

```
Cash Flow Summary
-------------------------------------------------------
  Period:            2024-07-01 to 2024-12-31
  Transactions:      194
  Total inflows:     £     XXX,XXX.XX
  Total outflows:    £    -XXX,XXX.XX
  Net cash flow:     £      XX,XXX.XX
  Avg daily net:     £         XXX.XX
```

Plus `output/cashflow_dashboard.png` with four panels:
- Daily inflows (green) vs outflows (red)
- Cumulative running balance
- Monthly net (green / red bars)
- Top categories by net contribution

## Use your own data

Drop a CSV with these columns at `path/to/transactions.csv`:

| Column | Required | Description |
|---|---|---|
| `date` | yes | `YYYY-MM-DD` |
| `amount` | yes | Signed; positive = inflow, negative = outflow |
| `category` | yes | String label used for grouping |
| `description` | no | Human-readable detail |

Then run:

```bash
python cashflow_analyzer.py --input path/to/transactions.csv
```

## Regenerating sample data

The sample CSV is produced by `examples/generate_sample.py`, which uses only the standard library (no extra deps). To regenerate or tweak the synthetic dataset:

```bash
python examples/generate_sample.py
```

Edit the script to change date range, categories, frequencies, or amount ranges.

## Tech stack

- **Python 3.10+**
- **pandas** — transaction loading, group-by aggregation, time-series resampling
- **matplotlib** — dashboard rendering

## Notes on design

- **Signed amounts** keep the schema simple: a single `amount` column with inflows positive and outflows negative removes the ambiguity of an `inflow`/`outflow` type field.
- **Time-series aggregation** uses pandas' `Grouper(freq=...)` for arbitrary periods — daily, weekly, monthly all work the same way.
- **Categories are inferred from the data**, not hard-coded, so the analyzer adapts to any chart of accounts.

## Disclaimer

Sample data is synthetic and randomly generated. The analyzer is a learning project — not accounting software. Not financial advice.
