"""Entry point. Run with: python main.py"""

from config.parameters import SimulationConfig
from engine.simulation_runner import run_simulation
from game.game_engine import GameEngine
from prediction.predictor import Predictor
from scenarios.oil_shock import OilShockScenario


REQUIRED_INPUTS = [
    ("policy_rate", "Policy Rate / 기준금리 (%)", 3.0, 0.0, 15.0),
    ("expected_inflation", "Expected Inflation / 기대 인플레이션 (%)", 2.0, -5.0, 15.0),
    ("government_spending", "Government Spending / 정부지출", 200.0, 0.0, 10000.0),
    ("gdp", "GDP / 국내총생산", 1000.0, 100.0, 10000.0),
    ("potential_gdp", "Potential GDP / 잠재 GDP", 1000.0, 100.0, 10000.0),
]

OPTIONAL_FACTORS = [
    ("war_risk", "전쟁 위험 / War Risk (0~1)", 0.0, 0.0, 1.0),
    ("oil_price_shock", "유가 충격 / Oil Price Shock (0~1)", 0.0, 0.0, 1.0),
    ("exchange_rate_pressure", "환율 압력 / Exchange Rate Pressure (0~1)", 0.0, 0.0, 1.0),
    ("disease_spread", "감염병 확산 / Disease Spread (0~1)", 0.0, 0.0, 1.0),
    ("population_decline", "인구 감소 / Population Decline (0~1)", 0.0, 0.0, 1.0),
    ("housing_price_growth", "주택가격 상승 / Housing Price Growth (0~1)", 0.0, 0.0, 1.0),
    ("demand_shock", "수요 충격 / Demand Shock (-1~1)", 0.0, -1.0, 1.0),
    ("supply_shock", "공급 충격 / Supply Shock (-1~1)", 0.0, -1.0, 1.0),
    ("productivity_shock", "생산성 충격 / Productivity Shock (-1~1)", 0.0, -1.0, 1.0),
]


def print_menu():
    print("\n===== 경제 시뮬레이터 =====")
    print("1. 기본 경제 시뮬레이션 실행")
    print("2. 경제위기 시나리오 실행")
    print("3. 사용자 입력 기반 다음 분기 경제 예측")
    print("4. 경제정책 게임 모드 실행")
    print("5. 경제 변수 요인 선택")


def read_float(label, default, lower, upper):
    raw = input(f"{label} [기본값 {default}]: ").strip()
    if raw == "":
        return default
    try:
        value = float(raw)
    except ValueError:
        print("숫자가 아니어서 기본값을 사용합니다.")
        return default
    if value < lower:
        print(f"입력값이 너무 낮아 {lower}로 보정합니다.")
        return lower
    if value > upper:
        print(f"입력값이 너무 높아 {upper}로 보정합니다.")
        return upper
    return value


def collect_required_inputs():
    print("\n===== 필수 변수 입력 =====")
    print("빈칸으로 Enter를 누르면 자동 추정/기본값을 사용합니다.")
    return {
        key: read_float(label, default, lower, upper)
        for key, label, default, lower, upper in REQUIRED_INPUTS
    }


def collect_optional_factors(existing_inputs=None):
    user_inputs = dict(existing_inputs or {})
    while True:
        print("\n===== 경제 충격 변수 선택 =====")
        for index, (_, label, _, _, _) in enumerate(OPTIONAL_FACTORS, start=1):
            print(f"{index}. {label}")
        print("0. 돌아가기")
        choice = input("추가할 변수 번호를 선택하세요: ").strip()
        if choice in ("", "0"):
            break
        if not choice.isdigit() or not (1 <= int(choice) <= len(OPTIONAL_FACTORS)):
            print("목록에 있는 번호를 입력해주세요.")
            continue
        key, label, default, lower, upper = OPTIONAL_FACTORS[int(choice) - 1]
        user_inputs[key] = read_float(label, default, lower, upper)
    return user_inputs


def collect_prediction_inputs():
    user_inputs = collect_required_inputs()
    answer = input("\n추가 경제 충격 변수를 입력하시겠습니까? (y/n) [n]: ").strip().lower()
    if answer == "y":
        user_inputs = collect_optional_factors(user_inputs)
    return user_inputs


def run_prediction_mode(config):
    predictor = Predictor()
    state, interpretation = predictor.run_prediction(collect_prediction_inputs())
    print()
    print(interpretation)
    print("\n저장된 결과 파일: outputs/results.csv")
    return state


def run_optional_factor_mode(config):
    predictor = Predictor()
    user_inputs = collect_optional_factors(collect_required_inputs())
    state, interpretation = predictor.run_prediction(user_inputs)
    print()
    print(interpretation)
    print("\n저장된 결과 파일: outputs/results.csv")
    return state


def run_scenario_mode(config):
    predictor = Predictor()
    state, interpretation = predictor.run_prediction(OilShockScenario().generate_shocks())
    print(interpretation)
    return state


def run_game_mode(config):
    GameEngine(config).start()


def main():
    config = SimulationConfig()
    print_menu()
    choice = input("번호를 선택하세요 [기본값 3]: ").strip() or "3"
    if choice == "1":
        run_simulation(config)
    elif choice == "2":
        run_scenario_mode(config)
    elif choice == "3":
        run_prediction_mode(config)
    elif choice == "4":
        run_game_mode(config)
    elif choice == "5":
        run_optional_factor_mode(config)
    else:
        run_prediction_mode(config)


if __name__ == "__main__":
    main()
