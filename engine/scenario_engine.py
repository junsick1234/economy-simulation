"""Scenario engine for next-quarter prediction."""

from utils.helpers import clamp


class ScenarioEngine:
    def default_state(self):
        return {
            "gdp": 1000.0,
            "previous_gdp": 1000.0,
            "potential_gdp": 1000.0,
            "output_gap": 0.0,
            "inflation": 2.0,
            "expected_inflation": 2.0,
            "target_inflation": 2.0,
            "policy_rate": 3.0,
            "neutral_rate": 2.0,
            "unemployment": 4.0,
            "natural_unemployment": 4.0,
            "consumption": 600.0,
            "investment": 200.0,
            "government_spending": 200.0,
            "baseline_government_spending": 200.0,
            "demand_shock": 0.0,
            "supply_shock": 0.0,
            "oil_shock": 0.0,
            "war_risk": 0.0,
            "war_shock": 0.0,
            "exchange_rate_pressure": 0.0,
            "exchange_rate_shock": 0.0,
            "disease_spread": 0.0,
            "logistics_shock": 0.0,
            "population_decline": 0.0,
            "housing_price_growth": 0.0,
            "productivity_shock": 0.0,
            "unemployment_shock": 0.0,
            "financial_instability_pressure": 0.0,
            "history": [],
        }

    def apply_user_inputs(self, state, user_inputs):
        s = state.copy()
        for key, value in user_inputs.items():
            if value is not None:
                s[key] = float(value)

        for key in ["war_risk", "oil_price_shock", "exchange_rate_pressure", "disease_spread", "population_decline", "housing_price_growth"]:
            s[key] = clamp(float(s.get(key, 0.0)), 0.0, 1.0)
        for key in ["demand_shock", "supply_shock", "productivity_shock"]:
            s[key] = clamp(float(s.get(key, 0.0)), -1.0, 1.0)

        s["gdp"] = clamp(float(s.get("gdp", 1000.0)), 100.0, 10000.0)
        s["potential_gdp"] = clamp(float(s.get("potential_gdp", 1000.0)), 100.0, 10000.0)
        s["policy_rate"] = clamp(float(s.get("policy_rate", 3.0)), 0.0, 15.0)
        s["expected_inflation"] = clamp(float(s.get("expected_inflation", 2.0)), -5.0, 15.0)
        s["inflation"] = s["expected_inflation"]
        s["previous_gdp"] = float(user_inputs.get("previous_gdp", s["gdp"]))

        if "consumption" not in user_inputs:
            s["consumption"] = s["gdp"] * 0.60
        if "investment" not in user_inputs:
            real_rate = s["policy_rate"] - s["expected_inflation"]
            s["investment"] = max(0.0, s["gdp"] * 0.20 - 4.0 * real_rate)

        s["war_shock"] = s["war_risk"] * 0.015
        s["oil_shock"] = s.get("oil_shock", 0.0) + s.get("oil_price_shock", 0.0) * 0.018 + s["war_risk"] * 0.008
        s["exchange_rate_shock"] = s["exchange_rate_pressure"] * 0.012
        s["logistics_shock"] = s["disease_spread"] * 0.012 + s["war_risk"] * 0.010
        s["unemployment_shock"] = s["disease_spread"] * 0.25
        s["financial_instability_pressure"] = s["war_risk"] * 0.012 + s["housing_price_growth"] * 0.012
        s["productivity_shock"] = clamp(s["productivity_shock"] - s["disease_spread"] * 0.006, -0.06, 0.06)

        s["demand_shock"] = clamp(
            s["demand_shock"]
            - s["war_risk"] * 0.008
            - s["disease_spread"] * 0.012
            - s["population_decline"] * 0.006
            - s.get("oil_price_shock", 0.0) * 0.003
            - s["exchange_rate_pressure"] * 0.003
            + s["housing_price_growth"] * 0.003,
            -0.08,
            0.08,
        )
        s["supply_shock"] = clamp(
            s["supply_shock"] + s["oil_shock"] + s["war_shock"] + s["logistics_shock"] + s["exchange_rate_shock"],
            -0.08,
            0.08,
        )
        s["potential_gdp"] *= 1 - s["population_decline"] * 0.010
        s["output_gap"] = (s["gdp"] - s["potential_gdp"]) / s["potential_gdp"] * 100
        return s
