"""
Project entry point.

Run this file with:
    python main.py

This file shows a simple menu and connects the user to basic simulation,
scenario mode, prediction mode, or game mode. Detailed logic lives in the
engine, models, scenarios, policies, prediction, and game packages.
"""

from config.parameters import SimulationConfig
from engine.simulation_runner import run_simulation
from game.game_engine import GameEngine
from prediction.predictor import Predictor
from scenarios.oil_shock import OilShockScenario


def print_menu() -> None:
    """Print the top-level simulator menu."""

    print("\n경제 시뮬레이터")
    print("1. 기본 경제 시뮬레이션 실행")
    print("2. 경제위기 시나리오 실행")
    print("3. 예측 모드 실행")
    print("4. 경제정책 게임 모드 실행")


def get_menu_choice() -> str:
    """Read a menu choice. If input is unavailable, use option 1."""

    print_menu()
    try:
        choice = input("번호를 선택하세요. 기본값은 1입니다: ").strip()
    except EOFError:
        choice = "1"

    return choice or "1"


def run_scenario_mode(config: SimulationConfig) -> None:
    """Run a simple placeholder scenario mode."""

    scenario = OilShockScenario()
    shocks = scenario.generate_shocks(period=1)
    print("\n경제위기 시나리오 모드")
    print(f"선택된 시나리오: {scenario.name}")
    print(f"예시 충격값: {shocks}")
    print("아직 시나리오 충격은 기본 엔진에 직접 연결하지 않았습니다.")
    print("우선 기본 시뮬레이션을 실행합니다.")
    run_simulation(config)


def run_prediction_mode(config: SimulationConfig) -> None:
    """Run basic simulation and pass results to the prediction placeholder."""

    print("\n예측 모드")
    results = run_simulation(config)
    predictor = Predictor()
    forecast = predictor.predict(results)
    print("\n예측 결과")
    print(forecast)


def run_game_mode(config: SimulationConfig) -> None:
    """Start the placeholder policy game mode."""

    print("\n경제정책 게임 모드")
    game = GameEngine(config)
    game.start()


def main() -> None:
    config = SimulationConfig()
    choice = get_menu_choice()

    if choice == "1":
        run_simulation(config)
    elif choice == "2":
        run_scenario_mode(config)
    elif choice == "3":
        run_prediction_mode(config)
    elif choice == "4":
        run_game_mode(config)
    else:
        print("알 수 없는 선택입니다. 기본 경제 시뮬레이션을 실행합니다.")
        run_simulation(config)


if __name__ == "__main__":
    main()
