"""
Configuration and state definitions.

This file contains:
- initial economic variables
- model parameters
- simulation length
- debug and plotting settings
"""

from dataclasses import dataclass


@dataclass
class EconomyState:
    """
    One-period macroeconomic state.

    Units:
    - gdp, potential_gdp: index values, with the initial economy near 1000.
    - output_gap: ratio. Example: 0.03 means actual GDP is 3% above potential GDP.
    - inflation, target_inflation: rate. Example: 0.02 means 2%.
    - unemployment_rate, employment_rate: labor-market rates. Example: 0.05 means 5%.
    - interest_rate, loan_rate, deposit_rate: rates. Example: 0.05 means 5%.
    - exchange_rate: exchange-rate index, with the initial value set to 1.0.
    - consumption, investment, government_spending, disposable_income, savings,
      net_exports: GDP-index flow variables.
    - tax_rate: rate. Example: 0.20 means 20%.
    """

    gdp: float = 1000.0
    potential_gdp: float = 1000.0
    output_gap: float = 0.0

    inflation: float = 0.02
    target_inflation: float = 0.02

    unemployment_rate: float = 0.05
    natural_unemployment_rate: float = 0.05
    employment_rate: float = 0.95

    interest_rate: float = 0.03
    loan_rate: float = 0.05
    deposit_rate: float = 0.02

    exchange_rate: float = 1.0

    consumption: float = 600.0
    investment: float = 200.0
    government_spending: float = 200.0
    tax_rate: float = 0.2
    disposable_income: float = 800.0
    savings: float = 200.0
    net_exports: float = 0.0

    consumption_shock: float = 0.0
    investment_shock: float = 0.0
    net_exports_shock: float = 0.0


@dataclass
class EconomicParameters:
    """
    Economic parameters and safety bounds.

    v0.2 is not a new macroeconomic model. It adds time delays, potential GDP
    growth, inflation inertia, and small external shocks to the v0.1 basic
    simulation so the economy stays stable but does not freeze.
    """

    monthly_potential_growth_rate: float = 0.001

    base_consumption: float = 125.0
    marginal_propensity_to_consume: float = 0.58
    interest_sensitivity_consumption: float = 25.0
    consumption_adjustment_speed: float = 0.30

    base_investment: float = 210.0
    demand_sensitivity_investment: float = 0.08
    interest_sensitivity_investment: float = 45.0
    investment_adjustment_speed: float = 0.25

    inflation_sensitivity: float = 0.06
    inflation_inertia: float = 0.70
    unemployment_sensitivity: float = 0.25

    neutral_interest_rate: float = 0.03
    inflation_response: float = 1.20
    unemployment_response: float = 0.40
    output_gap_response: float = 0.15
    min_interest_rate: float = 0.00
    max_interest_rate: float = 0.10
    loan_spread: float = 0.02
    deposit_spread: float = 0.01

    exchange_rate_sensitivity: float = 2.00
    min_exchange_rate: float = 0.50
    max_exchange_rate: float = 1.50
    exchange_rate_adjustment_speed: float = 0.35
    base_net_exports: float = -20.0
    export_sensitivity: float = 50.0

    consumption_shock_std: float = 2.0
    investment_shock_std: float = 2.0
    net_exports_shock_std: float = 1.5
    random_seed: int = 42

    min_inflation: float = -0.05
    max_inflation: float = 0.15
    min_unemployment_rate: float = 0.01
    max_unemployment_rate: float = 0.25
    min_gdp: float = 0.0
    min_consumption: float = 0.0
    min_investment: float = 0.0


@dataclass
class SimulationConfig:
    """Top-level runtime settings."""

    periods: int = 120
    print_each_period: bool = True
    print_first_rows: int = 30
    show_plots: bool = True
    save_plots: bool = False
    plot_output_dir: str = "outputs/plots"
    save_results: bool = False
    result_output_path: str = "outputs/results.csv"
   
    initial_state: EconomyState = None
    parameters: EconomicParameters = None

    def __post_init__(self) -> None:
        if self.initial_state is None:
            self.initial_state = EconomyState()
        if self.parameters is None:
            self.parameters = EconomicParameters()
