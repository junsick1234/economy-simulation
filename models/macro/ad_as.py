"""AD-AS stabilizer for next-quarter prediction."""

from utils.helpers import clamp


class ADASModel:
    """Apply small additional demand/supply/productivity effects."""

    def calculate(self, state):
        s = state.copy()
        gdp = float(s.get("gdp", 1000.0))
        potential_gdp = float(s.get("potential_gdp", 1000.0))
        demand_shock = float(s.get("demand_shock", 0.0))
        supply_shock = float(s.get("supply_shock", 0.0))
        productivity_shock = float(s.get("productivity_shock", 0.0))

        # Small residual effect only. Main GDP movement is handled in IS-MP.
        gdp_effect = clamp(0.10 * demand_shock - 0.08 * supply_shock + 0.08 * productivity_shock, -0.01, 0.01)
        s["ad_as_gdp_effect"] = gdp_effect
        s["gdp"] = gdp * (1 + gdp_effect)
        s["output_gap"] = ((s["gdp"] - potential_gdp) / potential_gdp * 100) if potential_gdp else 0.0
        return s
