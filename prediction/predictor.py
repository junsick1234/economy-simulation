"""Prediction controller."""

import csv
import json
from pathlib import Path

from engine.model_connector import ModelConnector
from engine.result_interpreter import ResultInterpreter
from engine.scenario_engine import ScenarioEngine


SHOCK_KEYS = [
    "war_risk",
    "oil_price_shock",
    "exchange_rate_pressure",
    "disease_spread",
    "population_decline",
    "housing_price_growth",
    "demand_shock",
    "supply_shock",
    "productivity_shock",
]


class Predictor:
    def __init__(self):
        self.scenario = ScenarioEngine()
        self.connector = ModelConnector()
        self.interpreter = ResultInterpreter()

    def run_prediction(self, user_inputs):
        state = self.scenario.default_state()
        state = self.scenario.apply_user_inputs(state, user_inputs)
        state["active_shocks"] = self.build_active_shocks(user_inputs)
        state = self.connector.run_models(state)
        interpretation = self.interpreter.format_prediction_result(state)
        self.save_results(state)
        return state, interpretation

    def build_active_shocks(self, user_inputs):
        active_shocks = {}
        for key in SHOCK_KEYS:
            value = float(user_inputs.get(key, 0.0) or 0.0)
            if abs(value) > 1e-6:
                active_shocks[key] = value
        return active_shocks

    def predict(self, results=None):
        _, interpretation = self.run_prediction({})
        return interpretation

    def save_results(self, state, path="outputs/results.csv"):
        keys = [
            "gdp",
            "potential_gdp",
            "output_gap",
            "inflation",
            "expected_inflation",
            "final_policy_rate",
            "policy_rate_change",
            "unemployment",
            "recession_probability",
            "inflation_risk_probability",
            "financial_instability_probability",
            "next_quarter_gdp",
            "next_quarter_inflation",
            "next_quarter_policy_rate",
            "next_quarter_unemployment",
            "active_shocks",
        ]
        row = {key: state.get(key) for key in keys}
        row["active_shocks"] = json.dumps(state.get("active_shocks", {}), ensure_ascii=False)
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=keys)
            writer.writeheader()
            writer.writerow(row)
