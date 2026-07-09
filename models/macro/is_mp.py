"""IS-MP model adjusted for next-quarter prediction."""

from utils.helpers import clamp


class ISMPModel:
    """Estimate quarter-level GDP movement from demand, rates, and shocks."""

    def calculate(self, state):
        s = state.copy()
        current_gdp = float(s.get("gdp", 1000.0))
        potential_gdp = float(s.get("potential_gdp", 1000.0))
        government_spending = float(s.get("government_spending", 200.0))
        baseline_government_spending = float(s.get("baseline_government_spending", 200.0))
        real_interest_rate = float(s.get("policy_rate", 3.0)) - float(s.get("expected_inflation", 2.0))

        government_spending_gap = (
            (government_spending - baseline_government_spending) / baseline_government_spending
            if baseline_government_spending
            else 0.0
        )
        demand_shock = float(s.get("demand_shock", 0.0))
        productivity_shock = float(s.get("productivity_shock", 0.0))
        oil_price_shock = float(s.get("oil_price_shock", 0.0))
        oil_shock = max(float(s.get("oil_shock", 0.0)), oil_price_shock)
        war_risk = float(s.get("war_risk", 0.0))
        supply_shock = float(s.get("supply_shock", 0.0))

        raw_gdp_change_rate = (
            0.0015 * government_spending_gap
            - 0.004 * real_interest_rate
            + 0.015 * demand_shock
            + 0.012 * productivity_shock
            - 0.010 * oil_shock
            - 0.012 * war_risk
            - 0.008 * supply_shock
        )
        quarter_lag_factor = 0.4
        gdp_change_rate = clamp(raw_gdp_change_rate * quarter_lag_factor, -0.04, 0.04)
        next_quarter_gdp = current_gdp * (1 + gdp_change_rate)

        s["real_interest_rate"] = real_interest_rate
        s["raw_gdp_change_rate"] = raw_gdp_change_rate
        s["gdp_change_rate"] = gdp_change_rate
        s["gdp"] = max(1.0, next_quarter_gdp)
        s["output_gap"] = ((s["gdp"] - potential_gdp) / potential_gdp * 100) if potential_gdp else 0.0
        return s
