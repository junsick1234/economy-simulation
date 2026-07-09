"""
Base scenario definitions.

Scenarios create shocks such as demand, supply, inflation, unemployment,
exchange-rate, or housing-price shocks.
"""


class BaseScenario:
    """Base class for economic crisis scenarios."""

    name = "Base Scenario"

    def generate_shocks(self, period: int) -> dict:
        """Return zero shocks by default."""

        return {
            "demand_shock": 0.0,
            "supply_shock": 0.0,
            "inflation_shock": 0.0,
            "unemployment_shock": 0.0,
            "exchange_rate_shock": 0.0,
            "housing_price_shock": 0.0,
        }
