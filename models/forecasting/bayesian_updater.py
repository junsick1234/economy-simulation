"""Bayesian-style risk updater."""

from utils.helpers import clamp


class BayesianUpdater:
    def calculate(self, state):
        s = state.copy()
        output_gap = float(s.get("output_gap", 0.0))
        inflation = float(s.get("inflation", 2.0))
        target = float(s.get("target_inflation", 2.0))
        unemployment = float(s.get("unemployment", 4.0))
        natural = float(s.get("natural_unemployment", 4.0))
        supply_pressure = float(s.get("supply_pressure", 0.0))

        recession = 0.18
        if output_gap < 0:
            recession += min(abs(output_gap) * 0.025, 0.25)
        if unemployment > natural:
            recession += min((unemployment - natural) * 0.025, 0.15)

        inflation_risk = 0.15
        if inflation > target:
            inflation_risk += min((inflation - target) * 0.05, 0.25)
        inflation_risk += min(supply_pressure * 0.08, 0.20)

        financial = 0.12 + float(s.get("financial_instability_pressure", 0.0))
        if abs(float(s.get("policy_rate_change", 0.0))) > 0.5:
            financial += 0.05

        s["recession_probability"] = clamp(recession, 0.0, 1.0)
        s["inflation_risk_probability"] = clamp(inflation_risk, 0.0, 1.0)
        s["financial_instability_probability"] = clamp(financial, 0.0, 1.0)
        return s
