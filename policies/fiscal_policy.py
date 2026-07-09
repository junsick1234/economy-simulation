"""Fiscal policy placeholder."""


class FiscalPolicy:
    """Future policy for government spending and tax changes."""

    def __init__(self, government_spending_change: float = 0.0, tax_rate_change: float = 0.0):
        self.government_spending_change = government_spending_change
        self.tax_rate_change = tax_rate_change

    def apply(self, state, params):
        state.government_spending += self.government_spending_change
        state.tax_rate += self.tax_rate_change
        return state
