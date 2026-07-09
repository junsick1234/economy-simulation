"""War risk scenario placeholder."""

from scenarios.base_scenario import BaseScenario


class WarRiskScenario(BaseScenario):
    """Future scenario for geopolitical risk and external uncertainty."""

    name = "War Risk"

    def generate_shocks(self, period: int) -> dict:
        shocks = super().generate_shocks(period)
        shocks["supply_shock"] = -4.0
        shocks["inflation_shock"] = 0.01
        return shocks
