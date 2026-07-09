"""Phillips Curve adjusted so supply shocks keep inflation pressure positive."""

from utils.helpers import clamp


class PhillipsCurveModel:
    """Calculate inflation from expectations, output gap, and supply pressure."""

    def calculate(self, state):
        s = state.copy()
        expected_inflation = float(s.get("expected_inflation", 2.0))
        output_gap = float(s.get("output_gap", 0.0))
        oil_price_shock = float(s.get("oil_price_shock", 0.0))
        oil_shock = max(float(s.get("oil_shock", 0.0)), oil_price_shock)
        war_risk = float(s.get("war_risk", 0.0))
        supply_shock = float(s.get("supply_shock", 0.0))
        exchange_rate_pressure = float(s.get("exchange_rate_pressure", 0.0))
        productivity_shock = float(s.get("productivity_shock", 0.0))

        supply_pressure = (
            0.9 * oil_shock
            + 0.8 * war_risk
            + 6.0 * max(supply_shock, 0.0)
            + 0.4 * exchange_rate_pressure
        )
        demand_pressure = clamp(0.15 * output_gap, -1.2, 1.5)
        productivity_relief = 0.4 * max(productivity_shock, 0.0)

        inflation = expected_inflation + demand_pressure + supply_pressure - productivity_relief
        if supply_pressure > 0.25:
            inflation = max(inflation, 0.4 + supply_pressure * 0.5)

        s["supply_pressure"] = supply_pressure
        s["demand_pressure"] = demand_pressure
        s["productivity_relief"] = productivity_relief
        s["inflation"] = clamp(inflation, -2.0, 15.0)
        s["inflation_change"] = s["inflation"] - float(s.get("expected_inflation", 2.0))
        return s
