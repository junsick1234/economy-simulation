"""Oil shock scenario."""


class OilShockScenario:
    name = "Oil Shock Scenario"

    def generate_shocks(self, period=1):
        return {"oil_price_shock": 0.5}
