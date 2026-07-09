"""Housing price boom scenario placeholder."""

from scenarios.base_scenario import BaseScenario


class HousingPriceBoomScenario(BaseScenario):
    """Future scenario for fast housing-price increases."""

    name = "Housing Price Boom"

    def generate_shocks(self, period: int) -> dict:
        shocks = super().generate_shocks(period)
        shocks["housing_price_shock"] = 0.05
        return shocks
