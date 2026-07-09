"""Financial crisis scenario placeholder."""

from scenarios.base_scenario import BaseScenario


class FinancialCrisisScenario(BaseScenario):
    """Future scenario for credit contraction and demand collapse."""

    name = "Financial Crisis"

    def generate_shocks(self, period: int) -> dict:
        shocks = super().generate_shocks(period)
        shocks["demand_shock"] = -8.0
        shocks["unemployment_shock"] = 0.02
        return shocks
