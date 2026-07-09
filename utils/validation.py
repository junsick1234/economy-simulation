"""
Validation and warning helpers.

This file keeps safety checks separate from the core simulation logic.
"""

from typing import List

from config.parameters import EconomicParameters, EconomyState
from utils.helpers import clamp


def apply_safety_bounds(state: EconomyState, params: EconomicParameters) -> None:
    """Apply safety bounds to prevent impossible values."""

    state.interest_rate = clamp(
        state.interest_rate,
        params.min_interest_rate,
        params.max_interest_rate,
    )
    state.inflation = clamp(
        state.inflation,
        params.min_inflation,
        params.max_inflation,
    )
    state.unemployment_rate = clamp(
        state.unemployment_rate,
        params.min_unemployment_rate,
        params.max_unemployment_rate,
    )
    state.exchange_rate = clamp(
        state.exchange_rate,
        params.min_exchange_rate,
        params.max_exchange_rate,
    )
    state.gdp = max(state.gdp, params.min_gdp)
    state.consumption = max(state.consumption, params.min_consumption)
    state.investment = max(state.investment, params.min_investment)


def check_warnings(period: int, row: dict) -> List[str]:
    """Return warning messages for abnormal values."""

    warnings = []

    if row["inflation"] > 0.10:
        warnings.append(f"Period {period}: Warning: inflation exceeds 10%")
    if row["interest_rate"] > 0.10:
        warnings.append(f"Period {period}: Warning: interest rate exceeds 10%")
    if row["exchange_rate"] <= 0:
        warnings.append(f"Period {period}: Warning: exchange rate is non-positive")
    if row["unemployment_rate"] < 0:
        warnings.append(f"Period {period}: Warning: unemployment rate is negative")
    if row["unemployment_rate"] > 0.25:
        warnings.append(f"Period {period}: Warning: unemployment rate exceeds 25%")
    if row["investment"] < 0:
        warnings.append(f"Period {period}: Warning: investment is negative")
    if row["consumption"] < 0:
        warnings.append(f"Period {period}: Warning: consumption is negative")
    if row["gdp"] < 0:
        warnings.append(f"Period {period}: Warning: GDP is negative")

    return warnings
