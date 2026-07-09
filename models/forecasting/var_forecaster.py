"""Next-quarter lightweight forecaster."""


class ForecastModel:
    """Forecast next-quarter values from final state, with bounded movement."""

    def calculate(self, state):
        s = state.copy()
        gdp = float(s.get("gdp", 1000.0))
        inflation = float(s.get("inflation", 2.0))
        policy_rate = float(s.get("final_policy_rate", s.get("policy_rate", 3.0)))
        unemployment = float(s.get("unemployment", 4.0))
        gdp_change_rate = float(s.get("gdp_change_rate", 0.0))

        s["next_quarter_gdp"] = gdp * (1 + max(min(gdp_change_rate * 0.5, 0.025), -0.025))
        s["next_quarter_inflation"] = inflation
        s["next_quarter_policy_rate"] = policy_rate
        s["next_quarter_unemployment"] = unemployment

        # Backward-compatible keys.
        s["predicted_gdp"] = s["next_quarter_gdp"]
        s["predicted_inflation"] = s["next_quarter_inflation"]
        s["predicted_policy_rate"] = s["next_quarter_policy_rate"]
        s["predicted_unemployment"] = s["next_quarter_unemployment"]
        s["forecast_horizon"] = 1
        return s
