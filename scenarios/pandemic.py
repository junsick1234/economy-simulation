"""Pandemic scenario placeholder."""

from scenarios.base_scenario import BaseScenario


class PandemicScenario(BaseScenario):
    """Future scenario for pandemic-driven demand and supply disruption."""

    name = "Pandemic"

    def generate_shocks(self, period: int) -> dict:
        shocks = super().generate_shocks(period)
        shocks["demand_shock"] = -5.0
        shocks["supply_shock"] = -3.0
        return shocks
