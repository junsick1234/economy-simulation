"""Function-first policy game engine for the Streamlit app."""

from __future__ import annotations

import random
from copy import deepcopy


try:
    from engine.model_connector import ModelConnector
except Exception:
    ModelConnector = None

try:
    from models.macro.taylor_rule import TaylorRuleModel
except Exception:
    TaylorRuleModel = None

try:
    from utils.helpers import clamp
except Exception:
    def clamp(value, lower, upper):
        return min(max(value, lower), upper)


SCENARIOS = [
    {
        "name": "유가 급등",
        "description": "국제 유가가 급등하며 생산비와 물가 압력이 높아졌습니다.",
        "shocks": {"oil_price_shock": 0.65, "supply_shock": 0.03, "demand_shock": -0.01},
    },
    {
        "name": "중동 전쟁",
        "description": "지정학적 긴장이 커지며 유가, 환율, 공급망 불안이 동시에 발생했습니다.",
        "shocks": {"war_risk": 0.75, "oil_price_shock": 0.45, "exchange_rate_pressure": 0.35},
    },
    {
        "name": "금융위기",
        "description": "금융시장 불안으로 투자와 소비 심리가 빠르게 약해졌습니다.",
        "shocks": {"demand_shock": -0.06, "housing_price_growth": 0.15, "financial_instability_pressure": 0.05},
    },
    {
        "name": "팬데믹",
        "description": "감염병 확산으로 소비와 생산활동이 위축되었습니다.",
        "shocks": {"disease_spread": 0.70, "demand_shock": -0.04, "productivity_shock": -0.03},
    },
    {
        "name": "소비심리 위축",
        "description": "가계의 소비심리가 낮아져 총수요가 둔화되었습니다.",
        "shocks": {"demand_shock": -0.05},
    },
    {
        "name": "반도체 수출 호황",
        "description": "주력 산업 수출이 개선되며 성장률과 투자 심리가 좋아졌습니다.",
        "shocks": {"demand_shock": 0.04, "productivity_shock": 0.03, "export_shock": 0.05},
    },
    {
        "name": "미국 금리 인상",
        "description": "해외 금리 상승으로 환율 압력과 금융시장 변동성이 커졌습니다.",
        "shocks": {"exchange_rate_pressure": 0.55, "demand_shock": -0.02},
    },
    {
        "name": "환율 급등",
        "description": "환율이 급등해 수입물가와 물가 불안이 확대되었습니다.",
        "shocks": {"exchange_rate_pressure": 0.70, "supply_shock": 0.02},
    },
    {
        "name": "경기 과열",
        "description": "수요가 강하게 늘어나 GDP와 물가가 모두 목표보다 높아졌습니다.",
        "shocks": {"demand_shock": 0.06, "housing_price_growth": 0.45},
    },
    {
        "name": "AI 생산성 혁신",
        "description": "생산성이 높아지며 성장 여력이 개선되고 물가 압력은 완화되었습니다.",
        "shocks": {"productivity_shock": 0.06, "demand_shock": 0.02},
    },
]


EVENT_CARD_POOL = [
    {
        "name": "유가 상승",
        "value": "+18%",
        "shocks": {"oil_price_shock": 0.18},
        "effects": {"inflation": "up", "gdp": "down", "unemployment": "up"},
    },
    {
        "name": "환율 상승",
        "value": "+12%",
        "shocks": {"exchange_rate_pressure": 0.12},
        "effects": {"inflation": "up", "exports": "up", "consumption": "down"},
    },
    {
        "name": "소비심리 악화",
        "value": "-8%",
        "shocks": {"demand_shock": -0.08},
        "effects": {"consumption": "down", "gdp": "down", "unemployment": "up"},
    },
    {
        "name": "공급망 불안",
        "value": "+10%",
        "shocks": {"supply_shock": 0.10},
        "effects": {"inflation": "up", "gdp": "down", "unemployment": "up"},
    },
    {
        "name": "금융불안 확대",
        "value": "+15%",
        "shocks": {"financial_instability_pressure": 0.15},
        "effects": {"investment": "down", "gdp": "down", "unemployment": "up"},
    },
    {
        "name": "생산성 개선",
        "value": "+6%",
        "shocks": {"productivity_shock": 0.06},
        "effects": {"gdp": "up", "inflation": "down", "unemployment": "down"},
    },
    {
        "name": "전쟁 위험",
        "value": "+20%",
        "shocks": {"war_risk": 0.20},
        "effects": {"inflation": "up", "gdp": "down", "unemployment": "up"},
    },
    {
        "name": "수출 호조",
        "value": "+9%",
        "shocks": {"export_shock": 0.09, "demand_shock": 0.03},
        "effects": {"exports": "up", "gdp": "up", "unemployment": "down"},
    },
]


EVENT_CARD_POOL.extend([
    {
        "name": "수출 둔화",
        "value": "-7%",
        "shocks": {"export_shock": -0.07, "demand_shock": -0.02},
        "effects": {"exports": "down", "gdp": "down", "unemployment": "up"},
    },
    {
        "name": "주택가격 상승",
        "value": "+14%",
        "shocks": {"housing_price_growth": 0.14},
        "effects": {"consumption": "mixed", "inflation": "up", "gdp": "mixed"},
    },
    {
        "name": "팬데믹 확산",
        "value": "+16%",
        "shocks": {"disease_spread": 0.16, "demand_shock": -0.03},
        "effects": {"consumption": "down", "gdp": "down", "unemployment": "up"},
    },
    {
        "name": "정부지출 확대",
        "value": "+11%",
        "shocks": {"government_spending_shock": 0.11, "demand_shock": 0.03},
        "effects": {"gdp": "up", "inflation": "up", "unemployment": "down"},
    },
    {
        "name": "투자심리 위축",
        "value": "-10%",
        "shocks": {"investment_shock": -0.10, "demand_shock": -0.03},
        "effects": {"investment": "down", "gdp": "down", "unemployment": "up"},
    },
    {
        "name": "임금 상승 압력",
        "value": "+8%",
        "shocks": {"supply_shock": 0.04},
        "effects": {"inflation": "up", "gdp": "mixed", "unemployment": "mixed"},
    },
    {
        "name": "경기 과열",
        "value": "+13%",
        "shocks": {"demand_shock": 0.08, "housing_price_growth": 0.12},
        "effects": {"gdp": "up", "inflation": "up", "unemployment": "down"},
    },
])


EFFECT_LABELS = {
    "inflation": "물가",
    "gdp": "GDP",
    "unemployment": "실업률",
    "exports": "수출",
    "consumption": "소비",
    "investment": "투자",
}


EFFECT_ARROWS = {
    "up": "▲",
    "down": "▼",
    "mixed": "―",
}


LAST_GAME = {}


def _round_state(state):
    rounded = {}
    for key, value in state.items():
        rounded[key] = round(value, 4) if isinstance(value, (int, float)) else value
    return rounded


def _active_shocks(shocks):
    return {key: value for key, value in shocks.items() if abs(float(value)) > 1e-6}


def generate_scenario():
    """Return one random economic scenario."""

    return deepcopy(random.choice(SCENARIOS))


def generate_event_cards(scenario=None):
    """Return three scenario-related event cards for one fixed game."""

    scenario_shocks = set((scenario or {}).get("shocks", {}).keys())
    related_cards = [
        card for card in EVENT_CARD_POOL
        if scenario_shocks.intersection(card.get("shocks", {}).keys())
    ]
    unrelated_cards = [
        card for card in EVENT_CARD_POOL
        if card not in related_cards
    ]

    if len(related_cards) >= 3:
        selected_cards = random.sample(related_cards, 3)
    else:
        selected_cards = related_cards[:]
        selected_cards.extend(
            random.sample(unrelated_cards, min(3 - len(selected_cards), len(unrelated_cards)))
        )

    return deepcopy(selected_cards[:3])


def format_event_card_effects(card):
    """Format an event card's effects for the Streamlit briefing screen."""

    formatted = []
    for key, direction in card.get("effects", {}).items():
        label = EFFECT_LABELS.get(key, key)
        arrow = EFFECT_ARROWS.get(direction, "―")
        formatted.append(f"{label} {arrow}")
    return " / ".join(formatted)


def generate_initial_state(scenario):
    """Create a bounded initial state and merge scenario shocks."""

    shocks = scenario.get("shocks", {})
    gdp = random.uniform(930.0, 1070.0)
    potential_gdp = random.uniform(980.0, 1040.0)
    expected_inflation = random.uniform(1.4, 3.2)
    policy_rate = random.uniform(2.0, 4.5)
    unemployment = random.uniform(3.2, 5.8)

    state = {
        "gdp": gdp,
        "previous_gdp": gdp,
        "potential_gdp": potential_gdp,
        "output_gap": ((gdp - potential_gdp) / potential_gdp) * 100,
        "policy_rate": policy_rate,
        "expected_inflation": expected_inflation,
        "inflation": expected_inflation,
        "target_inflation": 2.0,
        "neutral_rate": 2.0,
        "unemployment": unemployment,
        "natural_unemployment": 4.0,
        "consumption": gdp * random.uniform(0.56, 0.64),
        "investment": gdp * random.uniform(0.16, 0.23),
        "government_spending": random.uniform(180.0, 230.0),
        "baseline_government_spending": 200.0,
        "demand_shock": 0.0,
        "supply_shock": 0.0,
        "productivity_shock": 0.0,
        "oil_price_shock": 0.0,
        "war_risk": 0.0,
        "exchange_rate_pressure": 0.0,
        "disease_spread": 0.0,
        "population_decline": 0.0,
        "housing_price_growth": 0.0,
        "financial_instability_pressure": 0.0,
        "export_shock": 0.0,
        "pandemic_shock": 0.0,
    }
    state.update(shocks)
    state["active_shocks"] = _active_shocks(shocks)
    return _round_state(state)


def generate_targets(initial_state, scenario):
    """Generate game targets for policy rate, GDP, inflation, and unemployment."""

    state = deepcopy(initial_state)
    target_inflation = generate_target_inflation(state, scenario)
    state["target_inflation"] = target_inflation
    if TaylorRuleModel is not None:
        try:
            taylor_state = TaylorRuleModel().calculate(state)
            target_policy_rate = float(taylor_state.get("taylor_implied_rate", state.get("policy_rate", 3.0)))
        except Exception:
            target_policy_rate = _simple_taylor_rate(state)
    else:
        target_policy_rate = _simple_taylor_rate(state)

    return {
        "policy_rate": round(clamp(target_policy_rate, 0.0, 15.0), 2),
        "gdp": round(float(state.get("potential_gdp", 1000.0)), 2),
        "inflation": target_inflation,
        "unemployment": round(float(state.get("natural_unemployment", 4.0)), 2),
    }


def generate_target_inflation(state, scenario):
    """Choose a realistic inflation target near the current model state."""

    current = float(state.get("inflation", state.get("expected_inflation", 2.0)))
    supply_pressure = (
        0.5 * float(state.get("oil_price_shock", 0.0))
        + 0.4 * float(state.get("war_risk", 0.0))
        + 0.3 * max(float(state.get("supply_shock", 0.0)), 0.0)
        + 0.25 * float(state.get("exchange_rate_pressure", 0.0))
    )
    demand_pressure = 0.2 * max(float(state.get("demand_shock", 0.0)), 0.0)
    relief = 0.2 * max(float(state.get("productivity_shock", 0.0)), 0.0)
    center = current + supply_pressure + demand_pressure - relief
    target = random.uniform(center - 0.7, center + 0.6)
    rounded_target = round(clamp(target, 0.5, 5.0), 1)

    if rounded_target == 2.0:
        pressure = supply_pressure + demand_pressure - relief
        nudge = random.choice([0.2, 0.3, 0.4])
        rounded_target = 2.0 + nudge if current + pressure >= 2.0 else 2.0 - nudge
        rounded_target = round(clamp(rounded_target, 0.5, 5.0), 1)

    return rounded_target


def _simple_taylor_rate(state):
    inflation = float(state.get("inflation", state.get("expected_inflation", 2.0)))
    target = float(state.get("target_inflation", 2.0))
    output_gap = float(state.get("output_gap", 0.0))
    neutral_rate = float(state.get("neutral_rate", 2.0))
    return neutral_rate + 0.6 * (inflation - target) + 0.25 * output_gap


def apply_policy(state, policy):
    """Apply the player's rate decision to state."""

    s = deepcopy(state)
    direction = policy.get("direction", "hold")
    stance = policy.get("stance", "balanced")
    rate_change = float(policy.get("rate_change", 0.0) or 0.0)
    current_rate = float(s.get("policy_rate", 3.0))

    if direction == "raise":
        new_rate = current_rate + rate_change
    elif direction == "cut":
        new_rate = current_rate - rate_change
    else:
        new_rate = current_rate

    s["policy_rate"] = round(max(0.0, new_rate), 4)
    s = apply_policy_stance(s, stance)
    s["player_policy"] = {
        "direction": direction,
        "rate_change": rate_change if direction != "hold" else 0.0,
        "stance": stance,
        "previous_policy_rate": current_rate,
        "new_policy_rate": s["policy_rate"],
    }
    return s


def apply_policy_stance(state, stance):
    """Apply small game-only policy stance adjustments."""

    s = deepcopy(state)
    if stance == "price_stability":
        s["expected_inflation"] = float(s.get("expected_inflation", 2.0)) - 0.12
        s["inflation"] = float(s.get("inflation", s.get("expected_inflation", 2.0))) - 0.10
        s["demand_shock"] = float(s.get("demand_shock", 0.0)) - 0.006
        s["unemployment_shock"] = float(s.get("unemployment_shock", 0.0)) + 0.04
    elif stance == "growth_support":
        s["expected_inflation"] = float(s.get("expected_inflation", 2.0)) + 0.10
        s["inflation"] = float(s.get("inflation", s.get("expected_inflation", 2.0))) + 0.08
        s["demand_shock"] = float(s.get("demand_shock", 0.0)) + 0.008
        s["unemployment_shock"] = float(s.get("unemployment_shock", 0.0)) - 0.03
    else:
        s["demand_shock"] = float(s.get("demand_shock", 0.0)) + 0.001

    s["expected_inflation"] = clamp(float(s.get("expected_inflation", 2.0)), -5.0, 15.0)
    s["inflation"] = clamp(float(s.get("inflation", 2.0)), -2.0, 15.0)
    s["demand_shock"] = clamp(float(s.get("demand_shock", 0.0)), -1.0, 1.0)
    s["unemployment_shock"] = clamp(float(s.get("unemployment_shock", 0.0)), -2.0, 2.0)
    return s


def run_game_simulation(state):
    """Run the existing model connector, with a small fallback if imports fail."""

    if ModelConnector is not None:
        try:
            result = ModelConnector().run_models(deepcopy(state))
            result["recommended_policy_rate"] = result.get("final_policy_rate", result.get("policy_rate"))
            result["policy_rate"] = float(state.get("policy_rate", result.get("policy_rate", 0.0)))
            result["final_policy_rate"] = result["policy_rate"]
            return _ensure_result_fields(result)
        except Exception as exc:
            fallback = fallback_simulation(state)
            fallback["simulation_note"] = f"기존 엔진 호출 실패로 fallback 계산을 사용했습니다: {exc}"
            return fallback
    return fallback_simulation(state)


def fallback_simulation(state):
    """Temporary fallback until every web input is wired to the full engine."""

    s = deepcopy(state)
    gdp = float(s.get("gdp", 1000.0))
    potential = float(s.get("potential_gdp", 1000.0))
    policy_rate = float(s.get("policy_rate", 3.0))
    expected_inflation = float(s.get("expected_inflation", 2.0))
    demand = float(s.get("demand_shock", 0.0)) + float(s.get("export_shock", 0.0))
    supply = float(s.get("supply_shock", 0.0)) + float(s.get("oil_price_shock", 0.0)) * 0.03
    productivity = float(s.get("productivity_shock", 0.0))

    rate_gap = policy_rate - expected_inflation
    gdp_change = clamp(0.20 * demand - 0.12 * supply + 0.16 * productivity - 0.006 * rate_gap, -0.04, 0.04)
    inflation = expected_inflation + 8.0 * supply + 3.0 * demand - 0.20 * rate_gap - 2.0 * productivity
    new_gdp = gdp * (1 + gdp_change)
    output_gap = ((new_gdp - potential) / potential) * 100 if potential else 0.0
    unemployment = clamp(float(s.get("natural_unemployment", 4.0)) - 0.25 * output_gap, 1.0, 25.0)

    s.update({
        "gdp": round(new_gdp, 4),
        "output_gap": round(output_gap, 4),
        "inflation": round(clamp(inflation, -2.0, 15.0), 4),
        "final_policy_rate": round(policy_rate, 4),
        "policy_rate": round(policy_rate, 4),
        "unemployment": round(unemployment, 4),
    })
    return _ensure_result_fields(s)


def _ensure_result_fields(result):
    r = deepcopy(result)
    r["policy_rate"] = float(r.get("final_policy_rate", r.get("policy_rate", 0.0)))
    r["gdp"] = float(r.get("gdp", 0.0))
    r["inflation"] = float(r.get("inflation", r.get("expected_inflation", 0.0)))
    r["unemployment"] = float(r.get("unemployment", 0.0))
    return _round_state(r)


def check_goal(result, targets):
    """Return whether each result is inside the target tolerance."""

    tolerances = {
        "policy_rate": 1.2,
        "gdp": 100.0,
        "inflation": 1.0,
        "unemployment": 1.0,
    }
    return {
        key: abs(float(result.get(key, 0.0)) - float(targets.get(key, 0.0))) <= tolerance
        for key, tolerance in tolerances.items()
    }


def calculate_score(result, targets):
    """Calculate a 100-point score with four 25-point components."""

    tolerances = {
        "policy_rate": 1.2,
        "gdp": 100.0,
        "inflation": 1.0,
        "unemployment": 1.0,
    }
    item_scores = {}
    for key, tolerance in tolerances.items():
        diff = abs(float(result.get(key, 0.0)) - float(targets.get(key, 0.0)))
        item_scores[key] = round(max(0.0, 25.0 * (1.0 - diff / (tolerance * 2.0))), 2)

    total_score = round(sum(item_scores.values()), 2)
    return {"total_score": total_score, "items": item_scores}


def generate_headline(policy, result, score):
    """Create a simple policy-news headline."""

    direction = policy.get("direction", "hold")
    change = float(policy.get("rate_change", 0.0) or 0.0)
    inflation = float(result.get("inflation", 0.0))
    total = float(score.get("total_score", 0.0))

    if direction == "raise":
        if inflation > 3.0:
            return f"중앙은행, 기준금리 {change:.2f}%p 인상... 물가 안정 기대"
        return f"기준금리 {change:.2f}%p 인상... 선제적 안정 정책 선택"
    if direction == "cut":
        if total >= 75:
            return f"기준금리 {change:.2f}%p 인하 단행... 경기 회복 기대"
        return f"기준금리 인하 단행... 경기 부양과 물가 부담 사이의 선택"
    return "금리 동결 결정... 경기 둔화와 물가 압력 사이의 신중한 선택"


def generate_result_comment(result, targets, score):
    """Explain result distance from targets."""

    comments = []
    for key, label, unit in [
        ("gdp", "GDP", ""),
        ("inflation", "물가상승률", "%"),
        ("unemployment", "실업률", "%"),
    ]:
        result_value = float(result.get(key, 0.0))
        target_value = float(targets.get(key, 0.0))
        if abs(result_value - target_value) < 1e-6:
            comments.append(f"{label}는 목표치와 거의 일치했습니다.")
        elif result_value > target_value:
            comments.append(f"{label}는 목표치 {target_value:.2f}{unit}보다 높은 {result_value:.2f}{unit}입니다.")
        else:
            comments.append(f"{label}는 목표치 {target_value:.2f}{unit}보다 낮은 {result_value:.2f}{unit}입니다.")

    rate_gap = float(result.get("policy_rate", 0.0)) - float(targets.get("policy_rate", 0.0))
    if abs(rate_gap) <= 0.4:
        comments.append("기준금리는 현재 경제상황에 비교적 적절했습니다.")
    elif rate_gap > 0:
        comments.append("기준금리는 내부 권장 범위와 비교했을 때 다소 높았습니다.")
    else:
        comments.append("기준금리는 물가 압력과 경기 여건에 비해 낮게 설정되었습니다.")

    total = float(score.get("total_score", 0.0))
    if total >= 85:
        comments.append("종합적으로 목표에 매우 근접한 정책 판단입니다.")
    elif total >= 65:
        comments.append("일부 지표는 흔들렸지만 전반적으로 무난한 정책 판단입니다.")
    else:
        comments.append("목표와 차이가 커서 정책 조정이 더 필요했던 상황입니다.")
    return "\n".join(comments)


def start_new_game():
    """Create one complete one-shot game state."""

    scenario = generate_scenario()
    initial_state = generate_initial_state(scenario)
    event_cards = generate_event_cards(scenario)
    targets = generate_targets(initial_state, scenario)
    game = {
        "scenario": scenario,
        "initial_state": initial_state,
        "event_cards": event_cards,
        "targets": targets,
        "finished": False,
    }
    LAST_GAME.clear()
    LAST_GAME.update(deepcopy(game))
    return game


def finish_game(policy, game_state=None):
    """Finish one game from the current state and the player's policy."""

    game = deepcopy(game_state or LAST_GAME or start_new_game())
    state = apply_policy(game["initial_state"], policy)
    result = run_game_simulation(state)
    targets = game["targets"]
    goal_check = check_goal(result, targets)
    score = calculate_score(result, targets)
    headline = generate_headline(policy, result, score)
    comment = generate_result_comment(result, targets, score)
    finished = {
        **game,
        "policy": policy,
        "policy_applied_state": state,
        "result": result,
        "goal_check": goal_check,
        "score": score,
        "headline": headline,
        "comment": comment,
        "finished": True,
    }
    LAST_GAME.clear()
    LAST_GAME.update(deepcopy(finished))
    return finished


class GameEngine:
    """Compatibility wrapper for the existing terminal menu."""

    def __init__(self, config=None):
        self.config = config

    def start(self):
        return start_new_game()
