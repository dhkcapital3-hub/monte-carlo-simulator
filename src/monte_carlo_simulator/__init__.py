"""Monte Carlo Simulator — small, auditable what-if simulation.

A forecast gives one number. A Monte Carlo gives a thousand possible
futures and asks: how often does this work out? Simulate a portfolio
or a cash runway, and get percentiles and probabilities instead of a
single point estimate.

No API keys, no network calls, no black box. Every run is seeded, so
the same inputs always give the same answer, and every draft summary
is marked for human review before it goes to a board, investor, or
lender.
"""

from .commentary import draft_portfolio_commentary, draft_runway_commentary
from .simulation import percentile, simulate_portfolio, simulate_runway

__all__ = [
    "draft_portfolio_commentary",
    "draft_runway_commentary",
    "percentile",
    "simulate_portfolio",
    "simulate_runway",
]

__version__ = "0.1.0"
