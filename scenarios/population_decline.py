"""Population decline scenario placeholder."""

from scenarios.base_scenario import BaseScenario


class PopulationDeclineScenario(BaseScenario):
    """Future scenario for shrinking population and weak potential growth."""

    name = "Population Decline"

    def generate_shocks(self, period: int) -> dict:
        shocks = super().generate_shocks(period)
        shocks["demand_shock"] = -2.0
        return shocks
