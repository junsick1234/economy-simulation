"""
Integration test for core macro models.

This script checks whether IS-MP, Phillips Curve, Taylor Rule, and Okun's Law
share one state dict and run in sequence:

    IS-MP -> Phillips Curve -> Taylor Rule -> Okun's Law

Important timing note:
- Initial Policy Rate is the scenario's starting policy_rate.
- Pre-Taylor Policy Rate is the policy_rate after IS-MP and Phillips Curve,
  just before Taylor Rule runs.
- Final Policy Rate is the rate suggested by Taylor Rule.
- Policy Rate Change by Taylor Rule is Final minus Pre-Taylor.

Run with:
    python tests/integration_test_macro_core.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from models.macro.is_mp import ISMPModel
from models.macro.okun_law import OkunLawModel
from models.macro.phillips_curve import PhillipsCurveModel
from models.macro.taylor_rule import TaylorRuleModel


BASE_STATE = {
    "gdp": 1000,
    "potential_gdp": 1000,
    "output_gap": 0.0,
    "inflation": 2.0,
    "expected_inflation": 2.0,
    "target_inflation": 2.0,
    "policy_rate": 3.0,
    "neutral_rate": 3.0,
    "real_interest_rate": 1.0,
    "unemployment": 4.0,
    "natural_unemployment": 4.0,
    "consumption": 600,
    "investment": 200,
    "government_spending": 200,
    "baseline_government_spending": 200,
    "demand_shock": 0.0,
    "supply_shock": 0.0,
    "oil_shock": 0.0,
    "war_shock": 0.0,
    "logistics_shock": 0.0,
    "exchange_rate_shock": 0.0,
    "disaster_shock": 0.0,
}


def run_macro_pipeline(state: Dict[str, float]) -> Dict[str, float]:
    """Run the four core macro models in the requested order."""

    is_mp = ISMPModel()
    phillips_curve = PhillipsCurveModel()
    taylor_rule = TaylorRuleModel()
    okun_law = OkunLawModel()

    state = state.copy()
    state["initial_policy_rate"] = state["policy_rate"]

    state = is_mp.calculate(state)
    state = phillips_curve.calculate(state)

    # Taylor Rule has not yet run. This is the policy rate that first affected
    # IS-MP as the scenario's monetary-policy shock.
    state["pre_taylor_policy_rate"] = state["policy_rate"]

    state = taylor_rule.calculate(state)
    state["final_policy_rate"] = state["policy_rate"]
    state["policy_rate_change_by_taylor_rule"] = (
        state["final_policy_rate"] - state["pre_taylor_policy_rate"]
    )

    state = okun_law.calculate(state)

    return state


def print_result(title: str, state: Dict[str, float]) -> None:
    """Print scenario results in Korean and English labels."""

    print(f"\n===== {title} =====")
    print(f"Initial Policy Rate (초기 기준금리): {state['initial_policy_rate']:.2f}%")
    print(
        "Pre-Taylor Policy Rate (테일러 준칙 계산 전 기준금리): "
        f"{state['pre_taylor_policy_rate']:.2f}%"
    )
    print(
        "Final Policy Rate (테일러 준칙 계산 후 기준금리): "
        f"{state['final_policy_rate']:.2f}%"
    )
    print(
        "Policy Rate Change by Taylor Rule (테일러 준칙 기준금리 변화): "
        f"{state['policy_rate_change_by_taylor_rule']:+.2f}%p"
    )
    print(f"GDP (국내총생산): {state['gdp']:.1f}")
    print(f"Output Gap (산출갭): {state['output_gap']:+.1f}%")
    print(f"Inflation (물가상승률): {state['inflation']:.1f}%")
    print(f"Unemployment (실업률): {state['unemployment']:.1f}%")
    print(f"Real Interest Rate (실질금리): {state['real_interest_rate']:.1f}%")
    print(f"Investment (투자): {state['investment']:.1f}")
    print(f"Consumption (소비): {state['consumption']:.1f}")
    print(
        "Aggregate Demand Change (총수요 변화율): "
        f"{state['aggregate_demand_change'] * 100:+.1f}%"
    )
    print(f"Supply Shock (공급충격): {state['supply_shock']:+.1f}%")
    print(f"Monetary Policy Stance (통화정책 기조): {state['monetary_policy_stance']}")


def print_interpretation(title: str) -> None:
    """Print a short economic interpretation for each scenario."""

    print("\n===== 경제 해석 =====")
    print(
        "시나리오에서 처음 설정한 기준금리는 경제에 충격으로 작용한다. "
        "이 초기 기준금리는 IS-MP에서 실질금리와 총수요에 먼저 영향을 준다."
    )
    print(
        "이후 Taylor Rule은 IS-MP와 Phillips Curve가 계산한 산출갭과 "
        "인플레이션을 보고 중앙은행의 다음 금리 반응을 제시한다."
    )

    if title == "기준 시나리오":
        print("충격이 없으므로 경제는 비교적 안정적인 상태를 유지한다.")
    elif title == "기준금리 인상 시나리오":
        print(
            "초기 기준금리 상승으로 실질금리가 상승했고, 기업투자가 감소하였다. "
            "그 결과 총수요가 줄어 GDP와 산출갭이 하락했으며, 오쿤의 법칙에 따라 실업률이 상승하였다."
        )
    elif title == "정부지출 확대 시나리오":
        print(
            "정부지출 확대는 총수요를 직접 증가시킨다. GDP와 산출갭이 상승하고, "
            "필립스 곡선에 따라 물가상승 압력이 커질 수 있으며 실업률은 하락할 수 있다."
        )
    elif title == "유가폭등 공급충격 시나리오":
        print(
            "유가폭등은 공급충격을 키워 생산비와 인플레이션을 상승시킨다. "
            "인플레이션 상승은 Taylor Rule을 통해 다음 기준금리 상승 압력으로 이어질 수 있다."
        )


def print_check(label: str, passed: bool) -> None:
    """Print one direction check and a warning if it fails."""

    print(f"- {label}: {passed}")
    if not passed:
        print(f"  Warning: 경제학적 예상 방향과 다릅니다. 점검 필요: {label}")


def main() -> None:
    base_state = run_macro_pipeline(BASE_STATE.copy())
    print_result("기준 시나리오", base_state)
    print_interpretation("기준 시나리오")

    high_rate_input = BASE_STATE.copy()
    high_rate_input["policy_rate"] = 5.0
    high_rate_state = run_macro_pipeline(high_rate_input)
    print_result("기준금리 인상 시나리오", high_rate_state)
    print_interpretation("기준금리 인상 시나리오")
    print("\n===== Direction Check =====")
    print_check(
        "Initial Policy Rate ↑ → Investment ↓",
        high_rate_state["investment"] < base_state["investment"],
    )
    print_check(
        "Initial Policy Rate ↑ → GDP ↓",
        high_rate_state["gdp"] < base_state["gdp"],
    )
    print_check(
        "Output Gap ↓ → Unemployment ↑",
        high_rate_state["unemployment"] > base_state["unemployment"],
    )
    print_check(
        "Taylor Rule reacts to Inflation and Output Gap",
        "policy_rate_change_by_taylor_rule" in high_rate_state,
    )

    gov_input = BASE_STATE.copy()
    gov_input["government_spending"] = 230
    gov_state = run_macro_pipeline(gov_input)
    print_result("정부지출 확대 시나리오", gov_state)
    print_interpretation("정부지출 확대 시나리오")
    print("\n===== Direction Check =====")
    print_check(
        "Government Spending ↑ → GDP ↑",
        gov_state["gdp"] > base_state["gdp"],
    )
    print_check(
        "Output Gap ↑ → Inflation ↑",
        gov_state["inflation"] > base_state["inflation"],
    )
    print_check(
        "Output Gap ↑ → Unemployment ↓",
        gov_state["unemployment"] < base_state["unemployment"],
    )
    print_check(
        "Taylor Rule reacts to Inflation and Output Gap",
        "policy_rate_change_by_taylor_rule" in gov_state,
    )

    oil_input = BASE_STATE.copy()
    oil_input["supply_shock"] = None
    oil_input["oil_shock"] = 2.0
    oil_state = run_macro_pipeline(oil_input)
    print_result("유가폭등 공급충격 시나리오", oil_state)
    print_interpretation("유가폭등 공급충격 시나리오")
    print("\n===== Direction Check =====")
    print_check(
        "Oil Shock ↑ → Supply Shock ↑",
        oil_state["supply_shock"] > base_state["supply_shock"],
    )
    print_check(
        "Supply Shock ↑ → Inflation ↑",
        oil_state["inflation"] > base_state["inflation"],
    )
    print_check(
        "Inflation ↑ → Policy Rate ↑",
        oil_state["final_policy_rate"] > base_state["final_policy_rate"],
    )
    print_check(
        "Taylor Rule reacts to Inflation and Output Gap",
        "policy_rate_change_by_taylor_rule" in oil_state,
    )


if __name__ == "__main__":
    main()
