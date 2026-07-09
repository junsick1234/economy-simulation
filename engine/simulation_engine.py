"""
Core simulation engine.

This file contains the existing economic agents and the monthly update logic.
No IS-MP, AD-AS, Phillips Curve, Mundell-Fleming, or Bayesian model is added here.
"""

from dataclasses import asdict
from random import Random
from typing import List

import pandas as pd

from config.parameters import EconomicParameters, EconomyState
from utils.helpers import clamp
from utils.validation import apply_safety_bounds, check_warnings


DEBUG_COLUMNS = [
    "period",
    "gdp",
    "potential_gdp",
    "output_gap",
    "inflation",
    "target_inflation",
    "unemployment_rate",
    "natural_unemployment_rate",
    "employment_rate",
    "interest_rate",
    "loan_rate",
    "deposit_rate",
    "exchange_rate",
    "consumption",
    "investment",
    "government_spending",
    "net_exports",
    "disposable_income",
    "savings",
    "consumption_shock",
    "investment_shock",
    "net_exports_shock",
]

SUMMARY_COLUMNS = [
    "gdp",
    "potential_gdp",
    "output_gap",
    "inflation",
    "unemployment_rate",
    "employment_rate",
    "interest_rate",
    "loan_rate",
    "exchange_rate",
    "consumption",
    "investment",
    "government_spending",
    "net_exports",
    "disposable_income",
    "savings",
]


class Household:
    """Household sector: disposable income, consumption, and savings."""

    def update(
        self,
        state: EconomyState,
        params: EconomicParameters,
        income: float,
        consumption_shock: float,
    ) -> None:
        state.disposable_income = income * (1 - state.tax_rate)

        desired_consumption = (
            params.base_consumption
            + params.marginal_propensity_to_consume * state.disposable_income
            - params.interest_sensitivity_consumption * state.interest_rate
            + consumption_shock
        )
        desired_consumption = max(desired_consumption, params.min_consumption)

        state.consumption = state.consumption + params.consumption_adjustment_speed * (
            desired_consumption - state.consumption
        )
        state.savings = state.disposable_income - state.consumption
        state.consumption_shock = consumption_shock


class Firm:
    """Firm sector: investment response to loan rates and expected demand."""

    def update_investment(
        self,
        state: EconomyState,
        params: EconomicParameters,
        expected_demand: float,
        investment_shock: float,
    ) -> None:
        demand_effect = params.demand_sensitivity_investment * (
            expected_demand - state.potential_gdp
        )
        desired_investment = (
            params.base_investment
            + demand_effect
            - params.interest_sensitivity_investment * state.loan_rate
            + investment_shock
        )
        desired_investment = max(desired_investment, params.min_investment)

        state.investment = state.investment + params.investment_adjustment_speed * (
            desired_investment - state.investment
        )
        state.investment_shock = investment_shock


class Government:
    """Government sector: tax rate and government spending."""

    def __init__(self, government_spending: float, tax_rate: float):
        self.government_spending = government_spending
        self.tax_rate = tax_rate

    def update(self, state: EconomyState) -> None:
        state.government_spending = self.government_spending
        state.tax_rate = self.tax_rate


class CentralBank:
    """Central bank: policy interest rate based on previous macro state."""

    def update_interest_rate(self, state: EconomyState, params: EconomicParameters) -> None:
        raw_interest_rate = (
            params.neutral_interest_rate
            + params.inflation_response * (state.inflation - state.target_inflation)
            - params.unemployment_response
            * (state.unemployment_rate - state.natural_unemployment_rate)
            + params.output_gap_response * state.output_gap
        )
        state.interest_rate = clamp(
            raw_interest_rate,
            params.min_interest_rate,
            params.max_interest_rate,
        )


class CommercialBank:
    """Commercial bank: loan and deposit rates based on the policy rate."""

    def update_rates(self, state: EconomyState, params: EconomicParameters) -> None:
        state.loan_rate = state.interest_rate + params.loan_spread
        state.deposit_rate = max(state.interest_rate - params.deposit_spread, 0.0)


class ForeignSector:
    """Foreign sector: exchange-rate movement and net exports."""

    def update(
        self,
        state: EconomyState,
        params: EconomicParameters,
        net_exports_shock: float,
    ) -> None:
        target_exchange_rate = 1.0 - params.exchange_rate_sensitivity * (
            state.interest_rate - params.neutral_interest_rate
        )
        target_exchange_rate = clamp(
            target_exchange_rate,
            params.min_exchange_rate,
            params.max_exchange_rate,
        )

        state.exchange_rate = state.exchange_rate + params.exchange_rate_adjustment_speed * (
            target_exchange_rate - state.exchange_rate
        )
        state.net_exports = (
            params.base_net_exports
            + params.export_sensitivity * state.exchange_rate
            + net_exports_shock
        )
        state.net_exports_shock = net_exports_shock


class SimulationEngine:
    """Monthly simulation engine."""

    def __init__(
        self,
        initial_state: EconomyState,
        params: EconomicParameters,
        household: Household,
        firm: Firm,
        government: Government,
        central_bank: CentralBank,
        commercial_bank: CommercialBank,
        foreign_sector: ForeignSector,
    ):
        self.state = initial_state
        self.params = params
        self.household = household
        self.firm = firm
        self.government = government
        self.central_bank = central_bank
        self.commercial_bank = commercial_bank
        self.foreign_sector = foreign_sector
        self.random = Random(params.random_seed)
        self.history: List[dict] = []
        self.warnings: List[str] = []

    def draw_shocks(self) -> tuple[float, float, float]:
        """Draw small consumption, investment, and net-export shocks."""

        consumption_shock = self.random.gauss(0.0, self.params.consumption_shock_std)
        investment_shock = self.random.gauss(0.0, self.params.investment_shock_std)
        net_exports_shock = self.random.gauss(0.0, self.params.net_exports_shock_std)
        return consumption_shock, investment_shock, net_exports_shock

    def step(self, period: int, print_each_period: bool = False) -> None:
        """Run one monthly period."""

        previous_gdp = self.state.gdp
        previous_potential_gdp = self.state.potential_gdp
        consumption_shock, investment_shock, net_exports_shock = self.draw_shocks()

        self.central_bank.update_interest_rate(self.state, self.params)
        self.commercial_bank.update_rates(self.state, self.params)
        self.government.update(self.state)

        income = previous_gdp
        expected_demand = (
            self.state.consumption
            + self.state.government_spending
            + self.state.net_exports
        )

        self.household.update(self.state, self.params, income, consumption_shock)
        self.firm.update_investment(
            self.state,
            self.params,
            expected_demand,
            investment_shock,
        )
        self.foreign_sector.update(self.state, self.params, net_exports_shock)

        self.state.gdp = (
            self.state.consumption
            + self.state.investment
            + self.state.government_spending
            + self.state.net_exports
        )

        self.state.potential_gdp = previous_potential_gdp * (
            1 + self.params.monthly_potential_growth_rate
        )

        self.state.output_gap = (
            self.state.gdp - self.state.potential_gdp
        ) / self.state.potential_gdp

        self.state.inflation = (
            self.params.inflation_inertia * self.state.inflation
            + (1 - self.params.inflation_inertia) * self.state.target_inflation
            + self.params.inflation_sensitivity * self.state.output_gap
        )

        self.state.unemployment_rate = (
            self.state.natural_unemployment_rate
            - self.params.unemployment_sensitivity * self.state.output_gap
        )
        self.state.employment_rate = 1 - self.state.unemployment_rate

        apply_safety_bounds(self.state, self.params)

        row = asdict(self.state)
        row["period"] = period
        self.history.append(row)

        period_warnings = check_warnings(period, row)
        self.warnings.extend(period_warnings)

        if print_each_period:
            self.print_period_debug(row, period_warnings)

    def run(self, periods: int = 120, print_each_period: bool = True) -> pd.DataFrame:
        """Run the simulation and return the result DataFrame."""

        for period in range(1, periods + 1):
            self.step(period, print_each_period=print_each_period)

        return pd.DataFrame(self.history)

    def print_period_debug(self, row: dict, period_warnings: List[str]) -> None:
        """Print one-line debug output for a period."""

        print(
            f"period={row['period']:3.0f} | "
            f"gdp={row['gdp']:9.2f} | "
            f"potential={row['potential_gdp']:9.2f} | "
            f"gap={row['output_gap']:8.4f} | "
            f"inflation={row['inflation']:7.4f} | "
            f"unemployment={row['unemployment_rate']:7.4f} | "
            f"interest={row['interest_rate']:7.4f} | "
            f"exchange={row['exchange_rate']:7.4f} | "
            f"consumption={row['consumption']:9.2f} | "
            f"investment={row['investment']:9.2f} | "
            f"net_exports={row['net_exports']:9.2f}"
        )

        for warning in period_warnings:
            print(warning)
