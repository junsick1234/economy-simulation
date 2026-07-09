"""Exchange-rate pressure scenario placeholder."""

from scenarios.base_scenario import BaseScenario


class ExchangeRatePressureScenario(BaseScenario):
    """Future scenario for currency depreciation pressure."""

    name = "Exchange Rate Pressure"

    def generate_shocks(self, period: int) -> dict:
        shocks = super().generate_shocks(period)
        shocks["exchange_rate_shock"] = 0.05
        shocks["inflation_shock"] = 0.005
        return shocks
