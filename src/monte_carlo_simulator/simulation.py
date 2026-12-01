"""Monte Carlo simulation: what could happen, not what will happen.

A forecast gives one number. A Monte Carlo gives a thousand
possible futures and asks: how often does this work out? Two
simulations small businesses and investors actually need:

1. Portfolio — starting value, monthly contributions, expected
   return and volatility, over years. How often do you reach your
   target? How often do you dip below a floor?
2. Cash runway — starting cash, monthly net cash flow with a mean
   and a spread, over months. How often do you run out, and when?

Every run is seeded, so the same inputs always give the same
answer — a simulation you cannot reproduce is a story, not a number.
"""

from __future__ import annotations

import math
import random


def percentile(sorted_values: list[float], q: float) -> float:
    """Linear-interpolation percentile of a sorted list (q in 0–100)."""
    if not sorted_values:
        raise ValueError("percentile of an empty list")
    if len(sorted_values) == 1:
        return float(sorted_values[0])
    rank = q / 100 * (len(sorted_values) - 1)
    lo = math.floor(rank)
    hi = math.ceil(rank)
    if lo == hi:
        return float(sorted_values[int(rank)])
    weight = rank - lo
    return float(sorted_values[lo] * (1 - weight) + sorted_values[hi] * weight)


def simulate_portfolio(start_value: float, monthly_contribution: float,
                       annual_return_pct: float, annual_vol_pct: float,
                       years: int, n_sims: int = 1000, seed: int = 42,
                       target: float | None = None,
                       floor: float | None = None) -> dict:
    """Simulate a portfolio's future value, month by month.

    Monthly returns are drawn from a normal distribution with mean
    annual_return/12 and volatility annual_vol/sqrt(12). The
    contribution is added at the end of each month.
    """
    start_value = float(start_value)
    monthly_contribution = float(monthly_contribution)
    mean = annual_return_pct / 100 / 12
    vol = annual_vol_pct / 100 / math.sqrt(12)
    months = int(years) * 12
    if months <= 0:
        raise ValueError("years must be at least 1")
    if n_sims < 1:
        raise ValueError("n_sims must be at least 1")
    rng = random.Random(seed)
    finals = []
    ever_below_floor = 0
    for _ in range(n_sims):
        value = start_value
        below_floor = False
        for _ in range(months):
            value = value * (1 + rng.gauss(mean, vol)) + monthly_contribution
            if floor is not None and value < floor:
                below_floor = True
        finals.append(value)
        if below_floor:
            ever_below_floor += 1
    finals_sorted = sorted(finals)
    summary = {
        "start_value": start_value,
        "monthly_contribution": monthly_contribution,
        "annual_return_pct": annual_return_pct,
        "annual_vol_pct": annual_vol_pct,
        "years": years,
        "n_sims": n_sims,
        "seed": seed,
        "mean_final": round(sum(finals) / len(finals), 2),
        "p5": round(percentile(finals_sorted, 5), 2),
        "p25": round(percentile(finals_sorted, 25), 2),
        "median": round(percentile(finals_sorted, 50), 2),
        "p75": round(percentile(finals_sorted, 75), 2),
        "p95": round(percentile(finals_sorted, 95), 2),
    }
    if target is not None:
        summary["target"] = float(target)
        summary["prob_reach_target"] = round(
            sum(1 for v in finals if v >= target) / len(finals), 3)
    if floor is not None:
        summary["floor"] = float(floor)
        summary["prob_below_floor"] = round(ever_below_floor / len(finals), 3)
    return summary


def simulate_runway(start_cash: float, monthly_net_mean: float,
                    monthly_net_std: float, months: int,
                    n_sims: int = 1000, seed: int = 42) -> dict:
    """Simulate cash runway: when does the cash run out?

    Each month the cash moves by a normally distributed net flow.
    Out of cash means the balance hits zero or below. The median
    months-to-zero is computed over the simulations that run out.
    """
    start_cash = float(start_cash)
    months = int(months)
    if months <= 0:
        raise ValueError("months must be at least 1")
    if n_sims < 1:
        raise ValueError("n_sims must be at least 1")
    if monthly_net_std < 0:
        raise ValueError("monthly_net_std must not be negative")
    rng = random.Random(seed)
    months_to_zero = []
    final_cash = []
    for _ in range(n_sims):
        cash = start_cash
        zero_at = None
        for m in range(1, months + 1):
            cash += rng.gauss(monthly_net_mean, monthly_net_std)
            if cash <= 0 and zero_at is None:
                zero_at = m
        if zero_at is not None:
            months_to_zero.append(zero_at)
        final_cash.append(cash)
    final_sorted = sorted(final_cash)
    summary = {
        "start_cash": start_cash,
        "monthly_net_mean": monthly_net_mean,
        "monthly_net_std": monthly_net_std,
        "months": months,
        "n_sims": n_sims,
        "seed": seed,
        "prob_run_out": round(len(months_to_zero) / n_sims, 3),
        "median_final_cash": round(percentile(final_sorted, 50), 2),
        "p5_final_cash": round(percentile(final_sorted, 5), 2),
        "p95_final_cash": round(percentile(final_sorted, 95), 2),
    }
    if months_to_zero:
        zero_sorted = sorted(months_to_zero)
        summary["median_months_to_zero"] = round(
            percentile(zero_sorted, 50), 1)
        summary["p5_months_to_zero"] = round(percentile(zero_sorted, 5), 1)
        summary["p95_months_to_zero"] = round(percentile(zero_sorted, 95), 1)
    else:
        summary["median_months_to_zero"] = None
        summary["p5_months_to_zero"] = None
        summary["p95_months_to_zero"] = None
    return summary
