"""Monetary policy placeholder."""


class MonetaryPolicy:
    """Future policy for interest-rate guidance or central-bank actions."""

    def __init__(self, interest_rate_change: float = 0.0):
        self.interest_rate_change = interest_rate_change

    def apply(self, state, params):
        state.interest_rate += self.interest_rate_change
        return state
