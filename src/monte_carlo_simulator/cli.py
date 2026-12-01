"""Command line: run the example simulations and print the summary.

Usage:
    python -m monte_carlo_simulator.cli --example
    python -m monte_carlo_simulator.cli --csv examples/sample_scenarios.csv --sims 1000 --seed 42
"""

from __future__ import annotations

import argparse
import csv
import json
import sys

from .commentary import draft_portfolio_commentary, draft_runway_commentary
from .simulation import simulate_portfolio, simulate_runway

EXAMPLE_PORTFOLIO = {
    "start_value": 100000, "monthly_contribution": 2000,
    "annual_return_pct": 7, "annual_vol_pct": 15,
    "years": 10, "target": 500000, "floor": 50000,
}
EXAMPLE_RUNWAY = {
    "start_cash": 120000, "monthly_net_mean": -5000,
    "monthly_net_std": 8000, "months": 24,
}


def _print_portfolio(summary: dict) -> None:
    print(f"Portfolio: ${summary['start_value']:,.0f} start, "
          f"${summary['monthly_contribution']:,.0f}/month, "
          f"{summary['annual_return_pct']}% return, "
          f"{summary['annual_vol_pct']}% volatility, "
          f"{summary['years']} years, {summary['n_sims']} simulations")
    print(f"Mean final: ${summary['mean_final']:,.0f}")
    print(f"5th / 25th / median / 75th / 95th: "
          f"${summary['p5']:,.0f} / ${summary['p25']:,.0f} / "
          f"${summary['median']:,.0f} / ${summary['p75']:,.0f} / "
          f"${summary['p95']:,.0f}")
    if "prob_reach_target" in summary:
        print(f"Chance of reaching ${summary['target']:,.0f}: "
              f"{summary['prob_reach_target'] * 100:.1f}%")
    if "prob_below_floor" in summary:
        print(f"Chance of dipping below ${summary['floor']:,.0f}: "
              f"{summary['prob_below_floor'] * 100:.1f}%")
    print("\n" + draft_portfolio_commentary(summary))


def _print_runway(summary: dict) -> None:
    print(f"\nRunway: ${summary['start_cash']:,.0f} cash, "
          f"${summary['monthly_net_mean']:,.0f}/month net "
          f"(spread ${summary['monthly_net_std']:,.0f}), "
          f"{summary['months']} months, {summary['n_sims']} simulations")
    print(f"Chance of running out: {summary['prob_run_out'] * 100:.1f}%")
    if summary["median_months_to_zero"] is not None:
        print(f"Median months to zero: {summary['median_months_to_zero']:.0f} "
              f"(5th–95th: {summary['p5_months_to_zero']:.0f}–"
              f"{summary['p95_months_to_zero']:.0f})")
    print(f"Median final cash: ${summary['median_final_cash']:,.0f} "
          f"(5th–95th: ${summary['p5_final_cash']:,.0f}–"
          f"${summary['p95_final_cash']:,.0f})")
    print("\n" + draft_runway_commentary(summary))


def _example() -> None:
    p = EXAMPLE_PORTFOLIO
    summary = simulate_portfolio(
        p["start_value"], p["monthly_contribution"], p["annual_return_pct"],
        p["annual_vol_pct"], p["years"], n_sims=1000, seed=42,
        target=p["target"], floor=p["floor"])
    _print_portfolio(summary)
    r = EXAMPLE_RUNWAY
    runway = simulate_runway(
        r["start_cash"], r["monthly_net_mean"], r["monthly_net_std"],
        r["months"], n_sims=1000, seed=42)
    _print_runway(runway)


def _from_csv(path: str, n_sims: int, seed: int) -> None:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        summary = simulate_portfolio(
            float(r["start_value"]), float(r["monthly_contribution"]),
            float(r["annual_return_pct"]), float(r["annual_vol_pct"]),
            int(r["years"]), n_sims=n_sims, seed=seed,
            target=float(r["target"]) if r.get("target") else None,
            floor=float(r["floor"]) if r.get("floor") else None)
        print(f"\n{r['name']}:")
        print(json.dumps(summary, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(description="Monte Carlo Simulator")
    p.add_argument("--example", action="store_true", help="Run the built-in example")
    p.add_argument("--csv", help="Path to a scenarios CSV "
                   "(name,start_value,monthly_contribution,annual_return_pct,annual_vol_pct,years,target,floor)")
    p.add_argument("--sims", type=int, default=1000, help="Simulations per run")
    p.add_argument("--seed", type=int, default=42, help="Random seed")
    args = p.parse_args(argv)
    if args.example:
        _example()
        return 0
    if args.csv:
        _from_csv(args.csv, args.sims, args.seed)
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
