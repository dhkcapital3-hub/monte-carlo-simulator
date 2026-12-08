# Monte Carlo Simulator

[![Tests](https://github.com/dhkcapital3-hub/monte-carlo-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/dhkcapital3-hub/monte-carlo-simulator/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](pyproject.toml)

Small, auditable Monte Carlo simulation for startups and fractional CFOs.

No API keys. No network calls. No black box. Every run is seeded, so
the same inputs always give the same answer, and every draft summary
is marked for human review before it goes to a board, investor, or
lender.

Built by Diana Kwon.

## Who it's for

The founder or fractional CFO who is tired of a forecast that gives
one number and wants the honest answer instead: how often does this
work out?

## What it does

- **Portfolio simulation** — starting value, monthly contributions,
  expected return and volatility, over years. Returns the mean and
  the 5th / 25th / median / 75th / 95th percentile outcomes, the
  chance of reaching a target, and the chance of dipping below a floor.
- **Cash runway simulation** — starting cash, monthly net cash flow
  with a mean and a spread, over months. Returns the chance of
  running out, the median month it happens, and the spread of final
  cash.
- **Seeded and reproducible** — the same inputs and seed always give
  the same result.
- **Draft commentary** — deterministic first-draft text with the
  exact numbers filled in, and the reminder that a probability is
  not a promise.

## Install

```bash
pip install git+https://github.com/dhkcapital3-hub/monte-carlo-simulator.git
```

Or from source:

```bash
git clone https://github.com/dhkcapital3-hub/monte-carlo-simulator.git
cd monte-carlo-simulator
pip install -e ".[dev]"
```

## Quick start

```bash
python -m monte_carlo_simulator.cli --example
```

Or run several scenarios from a CSV
(`name,start_value,monthly_contribution,annual_return_pct,annual_vol_pct,years,target,floor`):

```bash
python -m monte_carlo_simulator.cli --csv examples/sample_scenarios.csv --sims 1000 --seed 42
```

The example, 1,000 simulations, seed 42. Portfolio: $100,000 start,
$2,000 a month, 7% expected return, 15% volatility, 10 years. Median
outcome **$518,277**; 5th to 95th percentile **$298,523 to $921,013**.
Chance of reaching $500,000: **54.1%**. Chance of ever dipping below
$50,000: **0.0%**. Runway: $120,000 cash, losing $5,000 a month on
average with an $8,000 spread, over 24 months. Chance of running out:
**51.2%** — and when it runs out, the median is month 20.

In Python:

```python
from monte_carlo_simulator import simulate_portfolio

s = simulate_portfolio(100000, 2000, 7, 15, 10,
                       n_sims=1000, seed=42, target=500000, floor=50000)
print(s["median"])  # 518276.62
print(s["prob_reach_target"])  # 0.541
```

## Tests

```bash
python -m pytest tests -q
```

Tests also run automatically on every push via GitHub Actions.

## Companion tools

[ai-cfo-toolkit](https://github.com/dhkcapital3-hub/ai-cfo-toolkit)
— the monthly close: budget vs actual variance, bear/base/bull
forecasts, cash runway, and a one-page monthly CFO pack.

[annual-budget-builder](https://github.com/dhkcapital3-hub/annual-budget-builder)
— turn last year's actuals into next year's monthly budget: growth
per line, seasonality phasing, quarterly totals, and a draft summary.

[cash-flow-forecaster](https://github.com/dhkcapital3-hub/cash-flow-forecaster)
— the 13-week cash view: weekly receipts and payments, rolling
ending cash, and the week the cash goes negative.

[accounts-receivable-tracker](https://github.com/dhkcapital3-hub/accounts-receivable-tracker)
— who owes what, how late it is, and who to call first: aging
buckets, DSO, and a ranked collections chase list.

[pricing-and-break-even-calculator](https://github.com/dhkcapital3-hub/pricing-and-break-even-calculator)
— what a price has to cover: contribution margin, break-even,
discount and cost-rise impact.

[mini-treasurer](https://github.com/dhkcapital3-hub/mini-treasurer)
— what the idle cash should earn: reserve, after-tax yield ranking,
and a laddered plan for high-yield savings, T-bills, and CDs.

## Status

v0.1.0 — early, focused, and intentionally small. The next steps
are real-world use: try it on your real portfolio and your real
cash, file issues for the distributions and horizons your business
actually needs, and tell us what the simulator is missing.

## License

MIT — see `LICENSE`.
