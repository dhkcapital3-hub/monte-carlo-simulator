"""Deterministic draft commentary for a Monte Carlo result.

The text only repeats numbers the simulation actually produced. It
never claims a probability is a promise — a 90% chance of reaching
a target still means one future in ten does not — and it is always
marked for human review before it goes to a board, investor, or lender.
"""

from __future__ import annotations


def draft_portfolio_commentary(summary: dict) -> str:
    """Write a first-draft, one-paragraph summary of a portfolio run."""
    lines = [
        f"Draft Monte Carlo summary ({summary['n_sims']} simulations, "
        f"seed {summary['seed']}): starting at "
        f"${summary['start_value']:,.0f} with "
        f"${summary['monthly_contribution']:,.0f}/month, "
        f"{summary['annual_return_pct']}% expected return and "
        f"{summary['annual_vol_pct']}% volatility over "
        f"{summary['years']} years.",
        f"Median outcome ${summary['median']:,.0f}; 5th to 95th "
        f"percentile ${summary['p5']:,.0f} to ${summary['p95']:,.0f}.",
    ]
    if "prob_reach_target" in summary:
        lines.append(
            f"Chance of reaching ${summary['target']:,.0f}: "
            f"{summary['prob_reach_target'] * 100:.1f}%.")
    if "prob_below_floor" in summary:
        lines.append(
            f"Chance of dipping below ${summary['floor']:,.0f} at any "
            f"point: {summary['prob_below_floor'] * 100:.1f}%.")
    lines.append("A probability is not a promise — it is the share of "
                 "simulated futures in which the outcome happened. "
                 "Human review required before sharing.")
    return " ".join(lines)


def draft_runway_commentary(summary: dict) -> str:
    """Write a first-draft, one-paragraph summary of a runway run."""
    lines = [
        f"Draft Monte Carlo runway summary ({summary['n_sims']} "
        f"simulations, seed {summary['seed']}): starting at "
        f"${summary['start_cash']:,.0f} with a monthly net flow of "
        f"${summary['monthly_net_mean']:,.0f} "
        f"(spread ${summary['monthly_net_std']:,.0f}) over "
        f"{summary['months']} months.",
        f"Chance of running out: {summary['prob_run_out'] * 100:.1f}%.",
    ]
    if summary["median_months_to_zero"] is not None:
        lines.append(
            f"When it runs out, the median is month "
            f"{summary['median_months_to_zero']:.0f} "
            f"(5th to 95th percentile: month "
            f"{summary['p5_months_to_zero']:.0f} to month "
            f"{summary['p95_months_to_zero']:.0f}).")
    lines.append("A probability is not a promise — it is the share of "
                 "simulated futures in which the outcome happened. "
                 "Human review required before sharing.")
    return " ".join(lines)
