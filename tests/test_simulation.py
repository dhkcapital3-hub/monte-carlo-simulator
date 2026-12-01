"""Tests for monte-carlo-simulator v0.1.0."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from monte_carlo_simulator import (
    draft_portfolio_commentary,
    draft_runway_commentary,
    percentile,
    simulate_portfolio,
    simulate_runway,
)
from monte_carlo_simulator.cli import main


def _example_portfolio():
    return simulate_portfolio(100000, 2000, 7, 15, 10,
                              n_sims=1000, seed=42,
                              target=500000, floor=50000)


def _example_runway():
    return simulate_runway(120000, -5000, 8000, 24, n_sims=1000, seed=42)


def test_zero_volatility_is_deterministic():
    s = simulate_portfolio(100000, 1000, 6, 0, 1, n_sims=5, seed=1)
    assert s["mean_final"] == 118503.34
    assert s["median"] == 118503.34
    assert s["p5"] == 118503.34
    assert s["p95"] == 118503.34


def test_same_seed_same_answer_different_seed_differs():
    a = _example_portfolio()
    b = _example_portfolio()
    assert a == b
    c = simulate_portfolio(100000, 2000, 7, 15, 10,
                           n_sims=1000, seed=7,
                           target=500000, floor=50000)
    assert c["median"] != a["median"]


def test_example_portfolio_numbers():
    s = _example_portfolio()
    assert s["median"] == 518276.62
    assert s["p5"] == 298523.45
    assert s["p95"] == 921013.22
    assert s["prob_reach_target"] == 0.541
    assert s["prob_below_floor"] == 0.0


def test_higher_return_raises_median_same_seed():
    low = simulate_portfolio(100000, 2000, 5, 15, 10, n_sims=1000, seed=42)
    high = simulate_portfolio(100000, 2000, 9, 15, 10, n_sims=1000, seed=42)
    assert high["median"] > low["median"]


def test_higher_volatility_widens_the_spread_same_seed():
    calm = simulate_portfolio(100000, 2000, 7, 5, 10, n_sims=1000, seed=42)
    wild = simulate_portfolio(100000, 2000, 7, 25, 10, n_sims=1000, seed=42)
    assert (wild["p95"] - wild["p5"]) > (calm["p95"] - calm["p5"])


def test_higher_target_is_less_likely():
    low = simulate_portfolio(100000, 2000, 7, 15, 10,
                             n_sims=1000, seed=42, target=400000)
    high = simulate_portfolio(100000, 2000, 7, 15, 10,
                              n_sims=1000, seed=42, target=700000)
    assert low["prob_reach_target"] >= high["prob_reach_target"]
    assert 0 <= low["prob_reach_target"] <= 1


def test_zero_std_runway_is_exact():
    r = simulate_runway(120000, -5000, 0, 24, n_sims=5, seed=1)
    assert r["prob_run_out"] == 1.0
    assert r["median_months_to_zero"] == 24.0
    assert r["median_final_cash"] == 0.0


def test_example_runway_numbers():
    r = _example_runway()
    assert r["prob_run_out"] == 0.512
    assert r["median_months_to_zero"] == 20.0
    assert r["p5_months_to_zero"] == 14.0
    assert r["p95_months_to_zero"] == 24.0


def test_percentile_known_values():
    assert percentile([1, 2, 3, 4, 5], 50) == 3.0
    assert percentile([10, 20, 30, 40], 25) == 17.5
    assert percentile([7], 90) == 7.0


def test_commentary_repeats_real_numbers_and_warns_probability_is_not_a_promise():
    p = _example_portfolio()
    text = draft_portfolio_commentary(p)
    assert "$518,277" in text
    assert "54.1%" in text
    assert "A probability is not a promise" in text
    assert "Human review required" in text
    r = _example_runway()
    rtext = draft_runway_commentary(r)
    assert "51.2%" in rtext
    assert "Human review required" in rtext


def test_cli_example_runs():
    assert main(["--example"]) == 0
