"""Model connector for next-quarter prediction."""

from models.forecasting.bayesian_updater import BayesianUpdater
from models.forecasting.var_forecaster import ForecastModel
from models.macro.ad_as import ADASModel
from models.macro.is_mp import ISMPModel
from models.macro.okun_law import OkunLawModel
from models.macro.phillips_curve import PhillipsCurveModel
from models.macro.taylor_rule import TaylorRuleModel


class ModelConnector:
    def __init__(self):
        self.is_mp = ISMPModel()
        self.phillips = PhillipsCurveModel()
        self.ad_as = ADASModel()
        self.taylor = TaylorRuleModel()
        self.okun = OkunLawModel()
        self.bayes = BayesianUpdater()
        self.forecast = ForecastModel()

    def run_models(self, state):
        s = state.copy()
        s["initial_policy_rate"] = float(s.get("policy_rate", 3.0))
        s = self.is_mp.calculate(s)
        s = self.phillips.calculate(s)
        s = self.ad_as.calculate(s)
        s["pre_taylor_policy_rate"] = float(s.get("policy_rate", s["initial_policy_rate"]))
        s = self.taylor.calculate(s)
        s = self.okun.calculate(s)
        s = self.bayes.calculate(s)
        s = self.forecast.calculate(s)
        return s
