"""Okun's Law model."""

from utils.helpers import clamp


class OkunLawModel:
    def calculate(self, state):
        s = state.copy()
        natural = float(s.get("natural_unemployment", 4.0))
        output_gap = float(s.get("output_gap", 0.0))
        unemployment_shock = float(s.get("unemployment_shock", 0.0))
        s["unemployment"] = clamp(natural - 0.25 * output_gap + unemployment_shock, 1.0, 25.0)
        return s
