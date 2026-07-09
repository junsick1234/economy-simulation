"""Taylor Rule with smoothing and monthly/quarterly realism."""

from utils.helpers import clamp


class TaylorRuleModel:
    def __init__(self, smoothing_weight=0.70, max_period_change=0.75):
        self.smoothing_weight = smoothing_weight
        self.max_period_change = max_period_change

    def calculate(self, state):
        s = state.copy()
        previous_rate = float(s.get("policy_rate", 3.0))
        neutral_rate = float(s.get("neutral_rate", 2.0))
        inflation = float(s.get("inflation", 2.0))
        target_inflation = float(s.get("target_inflation", 2.0))
        output_gap = float(s.get("output_gap", 0.0))

        taylor_implied_rate = neutral_rate + 0.6 * (inflation - target_inflation) + 0.25 * output_gap
        smoothed = previous_rate * self.smoothing_weight + taylor_implied_rate * (1 - self.smoothing_weight)
        final_rate = clamp(smoothed, previous_rate - self.max_period_change, previous_rate + self.max_period_change)
        final_rate = max(0.0, final_rate)

        s["taylor_implied_rate"] = taylor_implied_rate
        s["smoothed_policy_rate_before_clamp"] = smoothed
        s["final_policy_rate"] = final_rate
        s["policy_rate"] = final_rate
        s["policy_rate_change"] = final_rate - previous_rate
        return s
