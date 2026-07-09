"""Streamlit web app entry point."""

from __future__ import annotations

import base64
import html
import platform
import textwrap
from copy import deepcopy
from pathlib import Path

import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from game import game_engine as game_engine_module


finish_game = game_engine_module.finish_game
start_new_game = game_engine_module.start_new_game
format_event_card_effects = getattr(
    game_engine_module,
    "format_event_card_effects",
    lambda card: " / ".join(f"{key} {value}" for key, value in card.get("effects", {}).items()),
)


try:
    from engine.model_connector import ModelConnector
except Exception:
    ModelConnector = None

try:
    from utils.helpers import clamp
except Exception:
    def clamp(value, lower, upper):
        return min(max(value, lower), upper)


BASELINE_GDP = 1000.0
MEETING_ROOM_IMAGE = Path(__file__).parent / "assets" / "meeting_room.png"


st.set_page_config(page_title="경제 시뮬레이션", layout="wide")

if platform.system() == "Windows":
    plt.rcParams["font.family"] = "Malgun Gothic"
elif platform.system() == "Darwin":
    plt.rcParams["font.family"] = "AppleGothic"
else:
    plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False


def go_home():
    st.session_state.page = "home"


def go_game():
    st.session_state.page = "game"


def go_simulation():
    st.session_state.page = "simulation"


def initialize_session():
    st.session_state.setdefault("page", "home")
    st.session_state.setdefault("game_state", None)
    st.session_state.setdefault("game_policy", None)
    st.session_state.setdefault("game_result", None)
    st.session_state.setdefault("game_step", "briefing")


def render_home():
    render_home_styles()
    st.markdown(
        """
        <section class="home-hero">
            <div class="hero-kicker">IS-MP · Phillips Curve · Taylor Rule · Okun's Law</div>
            <h1>MACRO ECONOMIC SIMULATOR</h1>
            <p>경제를 이해하고, 정책을 결정하고, 미래를 예측해보세요.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            <div class="mode-card">
                <div class="mode-icon">🏛️</div>
                <h2>게임 모드</h2>
                <p>중앙은행 총재가 되어 주어진 경제 위기 속에서 최적의 정책을 선택하세요.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("게임 시작", use_container_width=True, key="home_game_start"):
            go_game()
            st.rerun()
    with col2:
        st.markdown(
            """
            <div class="mode-card">
                <div class="mode-icon">📈</div>
                <h2>시뮬레이션 모드</h2>
                <p>경제 변수와 정책 변수를 직접 입력하여 다음 분기의 경제 상황을 예측해보세요.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("시뮬레이션 시작", use_container_width=True, key="home_simulation_start"):
            go_simulation()
            st.rerun()

    st.markdown(
        """
        <section class="feature-section">
            <div class="feature-card">
                <strong>정책 결정</strong>
                <span>기준금리와 통화정책 선택이 경제에 미치는 영향을 실험합니다.</span>
            </div>
            <div class="feature-card">
                <strong>경제 예측</strong>
                <span>연결된 거시경제 모델로 다음 분기 GDP, 물가, 실업률을 계산합니다.</span>
            </div>
            <div class="feature-card">
                <strong>결과 분석</strong>
                <span>목표치와 결과를 비교해 정책 판단을 쉽게 해석합니다.</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_home_styles():
    st.markdown(
        """
        <style>
            html, body, [class*="css"] {
                font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
            }

            .stApp {
                background:
                    radial-gradient(circle at top left, rgba(219, 234, 254, 0.9), transparent 34rem),
                    linear-gradient(180deg, #f8fbff 0%, #ffffff 52%, #eef6ff 100%);
            }

            .block-container {
                max-width: 1120px;
                padding-top: 3.4rem;
            }

            .home-hero {
                text-align: center;
                padding: 2.5rem 1rem 2rem;
            }

            .hero-kicker {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                color: #2563eb;
                background: rgba(219, 234, 254, 0.8);
                border: 1px solid rgba(147, 197, 253, 0.8);
                border-radius: 999px;
                padding: 0.45rem 0.9rem;
                font-size: 0.86rem;
                font-weight: 700;
                margin-bottom: 1.2rem;
            }

            .home-hero h1 {
                color: #0f172a;
                font-size: 3.4rem;
                line-height: 1.08;
                font-weight: 900;
                letter-spacing: 0;
                margin: 0;
            }

            .home-hero p {
                color: #475569;
                font-size: 1.22rem;
                margin: 1rem auto 0;
            }

            .mode-card {
                min-height: 250px;
                background: rgba(255, 255, 255, 0.92);
                border: 1px solid #dbeafe;
                border-radius: 8px;
                box-shadow: 0 18px 45px rgba(37, 99, 235, 0.11);
                padding: 2rem;
                margin-top: 1.2rem;
                margin-bottom: 0.85rem;
            }

            .mode-icon {
                width: 3.5rem;
                height: 3.5rem;
                display: flex;
                align-items: center;
                justify-content: center;
                background: #eff6ff;
                border: 1px solid #bfdbfe;
                border-radius: 8px;
                font-size: 1.9rem;
                margin-bottom: 1.15rem;
            }

            .mode-card h2 {
                color: #0f172a;
                font-size: 1.45rem;
                font-weight: 800;
                margin: 0 0 0.8rem;
            }

            .mode-card p {
                color: #475569;
                font-size: 1rem;
                line-height: 1.7;
                margin: 0;
            }

            div.stButton > button {
                height: 3rem;
                border-radius: 8px;
                border: 1px solid #2563eb;
                background: #2563eb;
                color: white;
                font-weight: 800;
                box-shadow: 0 10px 22px rgba(37, 99, 235, 0.18);
            }

            div.stButton > button:hover {
                border: 1px solid #1d4ed8;
                background: #1d4ed8;
                color: white;
            }

            .feature-section {
                display: grid;
                grid-template-columns: repeat(3, minmax(0, 1fr));
                gap: 1rem;
                margin-top: 3rem;
                padding-bottom: 1.5rem;
            }

            .feature-card {
                background: rgba(255, 255, 255, 0.78);
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 1.15rem;
            }

            .feature-card strong {
                display: block;
                color: #0f172a;
                font-size: 1.03rem;
                margin-bottom: 0.45rem;
            }

            .feature-card span {
                color: #64748b;
                font-size: 0.92rem;
                line-height: 1.55;
            }

            @media (max-width: 760px) {
                .home-hero h1 {
                    font-size: 2.25rem;
                }

                .feature-section {
                    grid-template-columns: 1fr;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_game_mode():
    top_left, top_right = st.columns([3, 1])
    with top_left:
        st.title("게임모드")
        st.write("랜덤 경제상황을 보고 기준금리 결정을 한 번 내리는 정책 판단 게임입니다.")
    with top_right:
        if st.button("시작화면으로 돌아가기", use_container_width=True):
            go_home()
            st.rerun()

    if st.button("새 게임 시작"):
        st.session_state.game_state = start_new_game()
        st.session_state.game_policy = None
        st.session_state.game_result = None
        st.session_state.game_step = "briefing"

    if st.session_state.game_state is None:
        render_game_landing_preview()
        return

    game = st.session_state.game_state

    if st.session_state.game_step == "briefing":
        render_game_briefing(game)
        return

    scenario = game["scenario"]
    initial_state = game["initial_state"]
    targets = game["targets"]

    render_event_cards_summary(game.get("event_cards", []))
    st.caption(f"기본 시나리오: {scenario['name']}")
    st.write(scenario["description"])

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 초기 경제지표")
        st.dataframe(to_indicator_table(initial_state), use_container_width=True, hide_index=True)
    with col2:
        st.markdown("#### 목표치")
        st.dataframe(to_public_target_table(targets), use_container_width=True, hide_index=True)

    st.markdown("#### 정책 결정")
    direction_label = st.radio("정책 방향", ["인상", "동결", "인하"], horizontal=True)
    direction_map = {"인상": "raise", "동결": "hold", "인하": "cut"}
    rate_change = st.selectbox("기준금리 조정폭 (%p)", [0.25, 0.5, 0.75, 1.0])
    if direction_label == "동결":
        rate_change = 0.0
    stance_label = st.radio("정책 성향", ["물가 안정 우선", "경기 회복 우선", "균형 대응"], horizontal=True)
    stance_map = {
        "물가 안정 우선": "price_stability",
        "경기 회복 우선": "growth_support",
        "균형 대응": "balanced",
    }

    if st.button("정책 결정", type="primary"):
        policy = {
            "direction": direction_map[direction_label],
            "rate_change": rate_change,
            "stance": stance_map[stance_label],
        }
        st.session_state.game_policy = policy
        st.session_state.game_result = finish_game(policy, st.session_state.game_state)

    if st.session_state.game_result:
        show_game_result(st.session_state.game_result)
        render_debug_game_state(st.session_state.game_state)


def render_game_briefing(game):
    initial_state = game.get("initial_state", {})
    targets = game.get("targets", {})
    event_cards = game.get("event_cards", [])

    indicators_html = build_indicators_html(initial_state)
    event_cards_html = build_event_cards_html(event_cards)
    targets_html = build_targets_html(targets)
    image_url = get_meeting_room_image_url()
    briefing_html = build_game_briefing_document(
        image_url=image_url,
        indicators_html=indicators_html,
        event_cards_html=event_cards_html,
        targets_html=targets_html,
    )
    components.html(briefing_html, height=760, scrolling=False)

    _, action_col = st.columns([3, 1])
    with action_col:
        if st.button("정책 결정하기", type="primary", use_container_width=True):
            st.session_state.game_step = "policy_decision"
            st.rerun()
    render_debug_game_state(game)


def render_game_landing_preview():
    image_url = get_meeting_room_image_url()
    preview_html = build_game_landing_preview_document(image_url)
    components.html(preview_html, height=760, scrolling=False)


def render_event_cards_summary(event_cards):
    st.markdown(
        """
        <style>
            .decision-event-card {
                min-height: 118px;
                padding: 1rem 1.1rem;
                border: 1px solid rgba(34, 197, 94, 0.45);
                border-radius: 10px;
                background: rgba(15, 23, 42, 0.72);
                box-shadow: 0 10px 24px rgba(0, 0, 0, 0.18);
                color: #e5e7eb;
            }

            .decision-event-title {
                color: #f8fafc;
                font-size: 1rem;
                font-weight: 900;
                margin-bottom: 0.55rem;
            }

            .decision-event-title span {
                color: #60a5fa;
                font-weight: 900;
            }

            .decision-event-effect {
                color: #cbd5e1;
                font-size: 0.9rem;
                line-height: 1.45;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("#### 결정할 상황: 변수요인 카드 3개")
    if not event_cards:
        st.info("현재 게임 상태에 저장된 변수요인 카드가 없습니다. 새 게임 시작을 눌러 다시 생성해주세요.")
        return

    columns = st.columns(3)
    for index, card in enumerate(event_cards[:3]):
        with columns[index]:
            st.markdown(
                f"""
                <div class="decision-event-card">
                    <div class="decision-event-title">{html.escape(str(card.get("name", "")))} <span>{html.escape(str(card.get("value", "")))}</span></div>
                    <div class="decision-event-effect">영향: {html.escape(format_effects(card.get("effects", {})))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_debug_game_state(game):
    with st.expander("디버그: 현재 게임 상태 확인"):
        scenario = game.get("scenario", {})
        event_cards = game.get("event_cards", [])
        st.write("scenario:", scenario.get("name", ""))
        st.write("event_cards:", [card.get("name", "") for card in event_cards])


def build_game_landing_preview_document(image_url):
    return textwrap.dedent(f"""
        <!DOCTYPE html>
        <html lang="ko">
        <head>
        <meta charset="utf-8">
        <style>
            * {{
                box-sizing: border-box;
            }}

            html, body {{
                margin: 0;
                padding: 0;
                background: transparent;
            }}

            body, .briefing-scene, .briefing-scene * {{
                font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
            }}

            .briefing-scene {{
                position: relative;
                width: 100%;
                max-width: 1400px;
                margin: 0 auto;
                border-radius: 18px;
                overflow: hidden;
                border: 1px solid rgba(15, 23, 42, 0.18);
                box-shadow: 0 22px 55px rgba(15, 23, 42, 0.22);
                background: #111827;
            }}

            .briefing-bg {{
                display: block;
                width: 100%;
                height: auto;
                border-radius: 18px;
            }}

            .briefing-scene::after {{
                content: "";
                position: absolute;
                inset: 0;
                background: linear-gradient(180deg, rgba(15, 23, 42, 0.04), rgba(15, 23, 42, 0.16));
                pointer-events: none;
            }}

            .preview-copy {{
                position: absolute;
                left: 50%;
                top: 50%;
                transform: translate(-50%, -50%);
                z-index: 2;
                width: min(520px, 48%);
                padding: 1.25rem 1.4rem;
                border-radius: 18px;
                background: rgba(15, 23, 42, 0.70);
                color: white;
                text-align: center;
                backdrop-filter: blur(3px);
                border: 1px solid rgba(255, 255, 255, 0.18);
            }}

            .preview-copy strong {{
                display: block;
                font-size: 1.1rem;
                margin-bottom: 0.45rem;
            }}

            .preview-copy span {{
                display: block;
                color: #dbeafe;
                font-size: 0.92rem;
                line-height: 1.5;
            }}
        </style>
        </head>
        <body>
            <div class="briefing-scene">
                <img class="briefing-bg" src="{image_url}" alt="중앙은행 회의실">
                <div class="preview-copy">
                    <strong>경제상황 보고 대기 중</strong>
                    <span>새 게임 시작 버튼을 누르면 경제지표, 변수요인 카드, 정책 목표가 회의실 화면에 표시됩니다.</span>
                </div>
            </div>
        </body>
        </html>
    """).strip()


def build_indicators_html(initial_state):
    return "\n".join([
        build_data_row("현재 GDP", f"{float(initial_state.get('gdp', 0)):.0f}"),
        build_data_row("잠재 GDP", f"{float(initial_state.get('potential_gdp', 0)):.0f}"),
        build_data_row("물가상승률", f"{float(initial_state.get('inflation', 0)):.1f}%"),
        build_data_row("실업률", f"{float(initial_state.get('unemployment', 0)):.1f}%"),
        build_data_row("기준금리", f"{float(initial_state.get('policy_rate', 0)):.2f}%"),
    ])


def build_event_cards_html(event_cards):
    return "\n".join(build_event_card_html(card) for card in event_cards[:3])


def build_targets_html(targets):
    tolerance_html = (
        '<div class="tolerance-box">'
        '<strong>허용 오차</strong>'
        '<span>GDP ±100</span>'
        '<span>물가상승률 ±1.0%p</span>'
        '<span>실업률 ±1.0%p</span>'
        '<span>기준금리 평가는 내부 권장금리 기준 ±1.2%p</span>'
        '</div>'
    )
    return "\n".join([
        '<div class="target-guidance">GDP를 잠재수준에 가깝게 안정시키십시오.</div>',
        f'<div class="target-guidance">물가상승률을 {float(targets.get("inflation", 2.0)):.1f}% 근처로 안정시키십시오.</div>',
        f'<div class="target-guidance">실업률을 자연실업률 {float(targets.get("unemployment", 4.0)):.1f}% 근처로 유지하십시오.</div>',
        '<div class="target-guidance">기준금리는 경제상황에 맞게 판단하십시오.</div>',
        tolerance_html,
    ])


def build_data_row(label, value):
    label_text = html.escape(str(label))
    value_text = html.escape(str(value))
    return f'<div class="briefing-row"><span>{label_text}</span><strong>{value_text}</strong></div>'


def build_event_card_html(card):
    name = html.escape(str(card.get("name", "변수요인")))
    value = html.escape(str(card.get("value", "")))
    effects = html.escape(format_effects(card.get("effects", {})))
    return (
        '<div class="briefing-event-card">'
        f'<div class="event-name">{name} <span>{value}</span></div>'
        f'<div class="event-effect">영향: {effects}</div>'
        '</div>'
    )


def format_effects(effects):
    labels = {
        "inflation": "물가",
        "gdp": "GDP",
        "unemployment": "실업률",
        "exports": "수출",
        "consumption": "소비",
        "investment": "투자",
    }
    arrows = {
        "up": "▲",
        "down": "▼",
        "mixed": "―",
        "neutral": "―",
    }
    return " / ".join(
        f"{labels.get(key, key)} {arrows.get(direction, '―')}"
        for key, direction in effects.items()
    )


def get_meeting_room_image_url():
    if not MEETING_ROOM_IMAGE.exists():
        return ""
    encoded = base64.b64encode(MEETING_ROOM_IMAGE.read_bytes()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"


def build_game_briefing_document(image_url, indicators_html, event_cards_html, targets_html):
    return textwrap.dedent(f"""
        <!DOCTYPE html>
        <html lang="ko">
        <head>
        <meta charset="utf-8">
        <style>
            * {{
                box-sizing: border-box;
            }}

            html, body {{
                margin: 0;
                padding: 0;
                background: transparent;
            }}

            body, .briefing-scene, .briefing-scene * {{
                font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
            }}

            .briefing-scene {{
                position: relative;
                width: 100%;
                max-width: 1400px;
                margin: 0 auto;
                border-radius: 18px;
                overflow: hidden;
                border: 1px solid rgba(15, 23, 42, 0.18);
                box-shadow: 0 22px 55px rgba(15, 23, 42, 0.22);
                background: #111827;
            }}

            .briefing-bg {{
                display: block;
                width: 100%;
                height: auto;
                border-radius: 18px;
            }}

            .briefing-scene::after {{
                content: "";
                position: absolute;
                inset: 0;
                background: linear-gradient(180deg, rgba(15, 23, 42, 0.04), rgba(15, 23, 42, 0.16));
                pointer-events: none;
            }}

            .overlay-box {{
                position: absolute;
                z-index: 2;
                background: transparent;
                color: #0f172a;
                overflow: hidden;
                padding: 0;
                border: 0;
            }}

            .overlay-box h3 {{
                margin: 0 0 0.56rem;
                color: #0f172a;
                font-size: 16px;
                line-height: 1.2;
                font-weight: 900;
            }}

            .bubble-accent {{
                width: 38px;
                height: 4px;
                border-radius: 999px;
                margin-bottom: 0.48rem;
            }}

            .accent-blue {{ background: #2563eb; }}
            .accent-green {{ background: #16a34a; }}
            .accent-orange {{ background: #f97316; }}

            .briefing-row {{
                display: flex;
                justify-content: space-between;
                gap: 0.65rem;
                color: #1f2937;
                font-size: 13px;
                line-height: 1.45;
                border-bottom: 1px solid rgba(203, 213, 225, 0.75);
            }}

            .briefing-row:last-of-type {{
                border-bottom: 0;
            }}

            .briefing-row strong {{
                color: #0f172a;
                font-weight: 900;
            }}

            .indicators-box {{
                left: 13.4%;
                top: 10.2%;
                width: 21.8%;
                height: 23.5%;
            }}

            .events-box {{
                left: 54.0%;
                top: 8.7%;
                width: 28.4%;
                height: 27.0%;
            }}

            .targets-box {{
                left: 37.1%;
                top: 55.5%;
                width: 28.5%;
                height: 25.0%;
            }}

            .briefing-event-card {{
                border-top: 1px solid rgba(203, 213, 225, 0.72);
                padding: 0.36rem 0 0.31rem;
            }}

            .briefing-event-card:first-child {{
                border-top: 0;
                padding-top: 0;
            }}

            .event-name {{
                color: #111827;
                font-weight: 800;
                margin-bottom: 0.18rem;
                font-size: 13px;
                line-height: 1.25;
            }}

            .event-name span {{
                color: #2563eb;
                font-weight: 900;
            }}

            .event-effect {{
                color: #334155;
                font-size: 11px;
                line-height: 1.25;
            }}

            .target-guidance {{
                color: #1f2937;
                font-size: 12px;
                line-height: 1.38;
                padding: 0.12rem 0;
            }}

            .tolerance-box {{
                margin-top: 0.42rem;
                padding-top: 0.36rem;
                border-top: 1px solid rgba(251, 146, 60, 0.7);
                background: transparent;
                color: #475569;
                font-size: 11px;
                line-height: 1.22;
            }}

            .tolerance-box strong,
            .tolerance-box span {{
                display: block;
            }}

            .tolerance-box strong {{
                color: #9a3412;
                margin-bottom: 0.25rem;
            }}
        </style>
        </head>
        <body>
        <div class="briefing-scene">
            <img class="briefing-bg" src="{image_url}" alt="중앙은행 회의실">
            <div class="overlay-box indicators-box">
                <div class="bubble-accent accent-blue"></div><h3>경제지표 보고</h3>{indicators_html}
            </div>
            <div class="overlay-box events-box">
                <div class="bubble-accent accent-green"></div><h3>변수요인 카드</h3>{event_cards_html}
            </div>
            <div class="overlay-box targets-box">
                <div class="bubble-accent accent-orange"></div><h3>정책 목표</h3>{targets_html}
            </div>
        </div>
        </body>
        </html>
    """).strip()


def show_game_result(game_result):
    result = game_result["result"]
    targets = game_result["targets"]
    goal_check = game_result["goal_check"]
    score = game_result["score"]

    st.subheader(game_result["headline"])
    st.metric("총점", f"{score['total_score']:.1f}점")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### 결과")
        st.dataframe(to_indicator_table(result), use_container_width=True, hide_index=True)
    with col2:
        st.markdown("#### 목표 달성")
        st.dataframe(
            pd.DataFrame([
                {"항목": label_for_key(key), "달성 여부": "달성" if value else "미달성"}
                for key, value in goal_check.items()
            ]),
            use_container_width=True,
            hide_index=True,
        )
    with col3:
        st.markdown("#### 항목별 점수")
        st.dataframe(
            pd.DataFrame([
                {"항목": label_for_key(key), "점수": value}
                for key, value in score["items"].items()
            ]),
            use_container_width=True,
            hide_index=True,
        )

    st.markdown("#### 경제 해설")
    st.write(game_result["comment"])
    render_game_result_charts(game_result["initial_state"], result, targets)


def render_simulation_mode():
    top_left, top_right = st.columns([3, 1])
    with top_left:
        st.title("시뮬레이션모드")
        st.write("직접 입력한 경제지표와 충격 변수를 기존 계산 엔진에 넣어 다음 분기 결과를 확인합니다.")
    with top_right:
        if st.button("시작화면으로 돌아가기", use_container_width=True):
            go_home()
            st.rerun()

    with st.form("simulation_form"):
        st.markdown("#### 필수 입력값")
        st.info(f"현재 기준 GDP: {BASELINE_GDP:.0f}")
        col1, col2, col3 = st.columns(3)
        with col1:
            policy_rate = st.number_input("기준금리 (%)", value=3.0, min_value=0.0, max_value=15.0, key="sim_policy_rate")
            expected_inflation = st.number_input("기대인플레이션 (%)", value=2.0, min_value=-5.0, max_value=15.0, key="sim_expected_inflation")
            current_inflation = st.number_input("현재 물가상승률 (%)", value=2.0, min_value=-5.0, max_value=15.0, key="sim_current_inflation")
        with col2:
            current_unemployment = st.number_input("현재 실업률 (%)", value=4.0, min_value=0.0, max_value=30.0, key="sim_current_unemployment")
            consumption = st.number_input("소비", value=600.0, min_value=0.0, max_value=10000.0, key="sim_consumption")
            investment = st.number_input("투자", value=200.0, min_value=0.0, max_value=10000.0, key="sim_investment")
        with col3:
            government_spending = st.number_input("정부지출", value=200.0, min_value=0.0, max_value=10000.0, key="sim_government_spending")

        st.markdown("#### 선택 입력값")
        col4, col5, col6 = st.columns(3)
        with col4:
            oil_shock = st.number_input("유가충격", value=0.0, min_value=0.0, max_value=1.0, key="sim_oil_shock")
            war_shock = st.number_input("전쟁위험", value=0.0, min_value=0.0, max_value=1.0, key="sim_war_shock")
            exchange_rate_shock = st.number_input("환율충격", value=0.0, min_value=0.0, max_value=1.0, key="sim_exchange_rate_shock")
        with col5:
            demand_shock = st.number_input("수요충격", value=0.0, min_value=-1.0, max_value=1.0, key="sim_demand_shock")
            supply_shock = st.number_input("공급충격", value=0.0, min_value=-1.0, max_value=1.0, key="sim_supply_shock")
            financial_stress = st.number_input("금융불안", value=0.0, min_value=0.0, max_value=1.0, key="sim_financial_stress")
        with col6:
            productivity_shock = st.number_input("생산성충격", value=0.0, min_value=-1.0, max_value=1.0, key="sim_productivity_shock")

        show_advanced = st.checkbox("고급 설정 보기", key="sim_show_advanced")
        advanced = {}
        if show_advanced:
            col7, col8, col9 = st.columns(3)
            with col7:
                advanced["target_inflation"] = st.number_input("target_inflation", value=2.0, key="sim_target_inflation")
                advanced["natural_unemployment"] = st.number_input("natural_unemployment", value=4.0, key="sim_natural_unemployment")
            with col8:
                advanced["phillips_alpha"] = st.number_input("phillips_alpha", value=0.15, key="sim_phillips_alpha")
                advanced["okun_beta"] = st.number_input("okun_beta", value=0.25, key="sim_okun_beta")
            with col9:
                advanced["taylor_phi_pi"] = st.number_input("taylor_phi_pi", value=0.60, key="sim_taylor_phi_pi")
                advanced["taylor_phi_y"] = st.number_input("taylor_phi_y", value=0.25, key="sim_taylor_phi_y")

        submitted = st.form_submit_button("계산 시작", type="primary")

    if submitted:
        before_state = {
            "gdp": BASELINE_GDP,
            "previous_gdp": BASELINE_GDP,
            "potential_gdp": BASELINE_GDP,
            "policy_rate": policy_rate,
            "expected_inflation": expected_inflation,
            "inflation": current_inflation,
            "unemployment": current_unemployment,
            "consumption": consumption,
            "investment": investment,
            "government_spending": government_spending,
            "net_exports": 0.0,
            "baseline_government_spending": 200.0,
            "oil_price_shock": oil_shock,
            "oil_shock": oil_shock,
            "war_risk": war_shock,
            "war_shock": war_shock,
            "exchange_rate_pressure": exchange_rate_shock,
            "exchange_rate_shock": exchange_rate_shock,
            "demand_shock": demand_shock,
            "supply_shock": supply_shock,
            "financial_stress": financial_stress,
            "financial_instability_pressure": financial_stress,
            "productivity_shock": productivity_shock,
            "target_inflation": advanced.get("target_inflation", 2.0),
            "natural_unemployment": advanced.get("natural_unemployment", 4.0),
            "neutral_rate": 2.0,
        }
        result = run_web_simulation(before_state)
        st.session_state.simulation_result = {"before": before_state, "after": result}

    if "simulation_result" in st.session_state:
        show_simulation_result(st.session_state.simulation_result)


def run_web_simulation(state):
    engine_state = build_engine_state_from_web_inputs(state)
    if ModelConnector is not None:
        try:
            return ModelConnector().run_models(deepcopy(engine_state))
        except Exception as exc:
            fallback = fallback_simulation(engine_state)
            fallback["simulation_note"] = f"기존 엔진 호출 실패로 fallback 계산을 사용했습니다: {exc}"
            return fallback
    return fallback_simulation(engine_state)


def build_engine_state_from_web_inputs(state):
    s = deepcopy(state)
    expenditure_total = (
        float(s.get("consumption", 0.0))
        + float(s.get("investment", 0.0))
        + float(s.get("government_spending", 0.0))
        + float(s.get("net_exports", 0.0))
    )
    expenditure_gap = (expenditure_total - BASELINE_GDP) / BASELINE_GDP
    s["expenditure_total"] = expenditure_total
    s["expenditure_gap"] = expenditure_gap
    s["demand_shock"] = clamp(float(s.get("demand_shock", 0.0)) + expenditure_gap, -1.0, 1.0)
    return s


def fallback_simulation(state):
    s = deepcopy(state)
    gdp = float(s.get("gdp", 1000.0))
    potential = float(s.get("potential_gdp", 1000.0))
    policy_rate = float(s.get("policy_rate", 3.0))
    expected_inflation = float(s.get("expected_inflation", 2.0))
    demand = float(s.get("demand_shock", 0.0))
    supply = float(s.get("supply_shock", 0.0)) + float(s.get("oil_shock", 0.0)) * 0.03
    productivity = float(s.get("productivity_shock", 0.0))

    real_rate = policy_rate - expected_inflation
    gdp_change = clamp(0.12 * demand - 0.10 * supply + 0.10 * productivity - 0.004 * real_rate, -0.04, 0.04)
    new_gdp = gdp * (1 + gdp_change)
    output_gap = ((new_gdp - potential) / potential) * 100 if potential else 0.0
    inflation = expected_inflation + 4.0 * supply + 1.5 * demand - 0.15 * real_rate
    unemployment = clamp(float(s.get("natural_unemployment", 4.0)) - 0.25 * output_gap, 1.0, 25.0)

    s.update({
        "gdp": new_gdp,
        "output_gap": output_gap,
        "inflation": clamp(inflation, -2.0, 15.0),
        "policy_rate": policy_rate,
        "final_policy_rate": policy_rate,
        "unemployment": unemployment,
    })
    return s


def show_simulation_result(simulation_result):
    before = simulation_result["before"]
    after = simulation_result["after"]
    baseline_gdp = float(before.get("previous_gdp", BASELINE_GDP))
    next_quarter_gdp = float(after.get("gdp", baseline_gdp))
    gdp_change = next_quarter_gdp - baseline_gdp

    st.subheader("시뮬레이션 결과")
    if after.get("simulation_note"):
        st.warning(after["simulation_note"])

    col1, col2, col3 = st.columns(3)
    col1.metric("현재 기준 GDP", f"{baseline_gdp:.0f}")
    col2.metric("다음 분기 GDP", f"{next_quarter_gdp:.0f}")
    col3.metric("GDP 변화량", f"{gdp_change:+.0f}")

    render_simulation_charts(before, after)
    render_before_after_table(before, after)


def render_simulation_charts(before_state, after_state):
    st.subheader("시뮬레이션 결과 그래프")
    st.caption("Before는 기존 경제상황, After는 정책과 충격 반영 후의 다음 분기 예측값입니다.")

    chart_col1, chart_col2 = st.columns(2)
    before_gdp = float(before_state.get("gdp", before_state.get("previous_gdp", BASELINE_GDP)))
    after_gdp = float(after_state.get("gdp", before_gdp))

    with chart_col1:
        fig, ax = plt.subplots(figsize=(5, 3))
        bars = ax.bar(["Before GDP", "After GDP"], [before_gdp, after_gdp], color=["#60a5fa", "#f97316"])
        ax.set_title("GDP Change")
        ax.set_ylabel("GDP")
        ax.set_ylim(0, max(before_gdp, after_gdp) * 1.18 if max(before_gdp, after_gdp) else 1)
        add_bar_labels(ax, bars, suffix="", decimals=0)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=False)
        plt.close(fig)

    with chart_col2:
        labels = ["Inflation", "Unemployment", "Policy Rate"]
        before_values = [
            float(before_state.get("inflation", before_state.get("expected_inflation", 0.0))),
            float(before_state.get("unemployment", 0.0)),
            float(before_state.get("policy_rate", 0.0)),
        ]
        after_values = [
            float(after_state.get("inflation", after_state.get("expected_inflation", 0.0))),
            float(after_state.get("unemployment", 0.0)),
            float(after_state.get("final_policy_rate", after_state.get("policy_rate", 0.0))),
        ]
        x_positions = range(len(labels))
        width = 0.36

        fig, ax = plt.subplots(figsize=(5, 3))
        before_bars = ax.bar([x - width / 2 for x in x_positions], before_values, width, label="Before", color="#60a5fa")
        after_bars = ax.bar([x + width / 2 for x in x_positions], after_values, width, label="After", color="#f97316")
        ax.set_title("Key Rate Indicators")
        ax.set_ylabel("Percent (%)")
        ax.set_xticks(list(x_positions))
        ax.set_xticklabels(labels, rotation=0)
        ax.set_ylim(0, max(before_values + after_values) * 1.25 if max(before_values + after_values) else 1)
        ax.legend()
        add_bar_labels(ax, before_bars, suffix="%", decimals=1)
        add_bar_labels(ax, after_bars, suffix="%", decimals=1)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=False)
        plt.close(fig)


def add_bar_labels(ax, bars, suffix="", decimals=1):
    for bar in bars:
        height = bar.get_height()
        label = f"{height:.{decimals}f}{suffix}"
        ax.annotate(
            label,
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
        )


def render_before_after_table(before_state, after_state):
    st.markdown("#### Before / After / 변화량 표")
    rows = []
    specs = [
        ("GDP", "gdp", ""),
        ("Inflation", "inflation", "%"),
        ("Unemployment", "unemployment", "%"),
        ("Policy Rate", "policy_rate", "%"),
    ]
    for label, key, unit in specs:
        before_value = get_simulation_metric(before_state, key)
        after_value = get_simulation_metric(after_state, key)
        rows.append({
            "항목": label,
            "Before": format_metric_value(before_value, unit),
            "After": format_metric_value(after_value, unit),
            "변화량": format_metric_value(after_value - before_value, unit, signed=True),
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def get_simulation_metric(state, key):
    if key == "policy_rate":
        return float(state.get("final_policy_rate", state.get("policy_rate", 0.0)))
    return float(state.get(key, state.get("expected_inflation", 0.0) if key == "inflation" else 0.0))


def format_metric_value(value, unit="", signed=False):
    sign = "+" if signed and value > 0 else ""
    decimals = 0 if unit == "" else 2
    return f"{sign}{value:.{decimals}f}{unit}"


def render_game_result_charts(before_state, after_state, targets):
    st.subheader("게임 결과 그래프")
    st.caption("GDP, 물가상승률, 실업률, 기준금리를 각각 분리해 Before / After / Target을 비교합니다. 기준금리 목표값은 공개하지 않습니다.")

    before_gdp = float(before_state.get("gdp", 0.0))
    after_gdp = float(after_state.get("gdp", 0.0))
    target_gdp = float(targets.get("gdp", 0.0))

    before_inflation = float(before_state.get("inflation", before_state.get("expected_inflation", 0.0)))
    after_inflation = float(after_state.get("inflation", 0.0))
    target_inflation = float(targets.get("inflation", 0.0))

    before_unemployment = float(before_state.get("unemployment", 0.0))
    after_unemployment = float(after_state.get("unemployment", 0.0))
    target_unemployment = float(targets.get("unemployment", 0.0))

    before_rate = float(before_state.get("policy_rate", 0.0))
    after_rate = float(after_state.get("final_policy_rate", after_state.get("policy_rate", 0.0)))
    target_rate = float(targets.get("policy_rate", 0.0))

    top_left, top_right = st.columns(2)
    with top_left:
        render_metric_chart("GDP", before_gdp, after_gdp, target_gdp, unit="", show_target=True)
    with top_right:
        render_metric_chart("Inflation", before_inflation, after_inflation, target_inflation, unit="%", show_target=True)

    bottom_left, bottom_right = st.columns(2)
    with bottom_left:
        render_metric_chart("Unemployment", before_unemployment, after_unemployment, target_unemployment, unit="%", show_target=True)
    with bottom_right:
        render_metric_chart("Policy Rate", before_rate, after_rate, target_rate, unit="%", show_target=True)
        st.caption(describe_policy_rate_assessment(after_rate, target_rate))


def render_metric_chart(title, before, after, target=None, unit="", show_target=True):
    labels = ["Before", "After"]
    values = [before, after]
    colors = ["#60a5fa", "#f97316"]

    if show_target and target is not None:
        labels.append("Target")
        values.append(target)
        colors.append("#22c55e")

    fig, ax = plt.subplots(figsize=(4.5, 3))
    bars = ax.bar(labels, values, color=colors)
    ax.set_title(title)
    ax.set_ylabel(unit if unit else "Value")
    upper = max(values) * 1.18 if max(values) > 0 else 1
    lower = min(0, min(values) * 1.18)
    ax.set_ylim(lower, upper)
    add_bar_labels(ax, bars, suffix=unit, decimals=1 if unit == "" else 2)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def describe_policy_rate_assessment(after_rate, target_rate):
    diff = after_rate - target_rate
    if abs(diff) <= 1.2:
        return "기준금리는 현재 경제상황에 비교적 적절했습니다."
    if diff > 1.2:
        return "기준금리는 내부 권장 범위와 비교했을 때 다소 높았습니다."
    return "기준금리는 물가 압력과 경기 상황에 비해 낮게 설정되었습니다."


def to_indicator_table(state):
    rows = []
    for key in ["gdp", "potential_gdp", "inflation", "expected_inflation", "unemployment", "policy_rate", "final_policy_rate"]:
        if key in state:
            rows.append({"항목": label_for_key(key), "값": round(float(state[key]), 2)})
    return pd.DataFrame(rows)


def to_public_target_table(targets):
    rows = [
        {"항목": "목표 GDP", "내용": f"{float(targets.get('gdp', 0)):.0f} 근처"},
        {"항목": "목표 물가상승률", "내용": f"{float(targets.get('inflation', 2.0)):.1f}% 근처"},
        {"항목": "목표 실업률", "내용": f"{float(targets.get('unemployment', 4.0)):.1f}% 근처"},
        {"항목": "기준금리 평가", "내용": "내부 권장금리와의 차이로 평가"},
    ]
    return pd.DataFrame(rows)


def to_simulation_result_table(state, baseline_gdp):
    next_quarter_gdp = float(state.get("gdp", baseline_gdp))
    rows = [
        {"항목": "현재 기준 GDP", "값": round(float(baseline_gdp), 2)},
        {"항목": "다음 분기 GDP", "값": round(next_quarter_gdp, 2)},
        {"항목": "GDP 변화량", "값": round(next_quarter_gdp - float(baseline_gdp), 2)},
    ]
    for key in ["inflation", "expected_inflation", "unemployment", "policy_rate", "final_policy_rate"]:
        if key in state:
            rows.append({"항목": label_for_key(key), "값": round(float(state[key]), 2)})
    return pd.DataFrame(rows)


def label_for_key(key):
    labels = {
        "gdp": "GDP",
        "potential_gdp": "잠재 GDP",
        "inflation": "물가상승률",
        "expected_inflation": "기대 인플레이션",
        "unemployment": "실업률",
        "policy_rate": "기준금리",
        "final_policy_rate": "최종 기준금리",
    }
    return labels.get(key, key)


def show_before_after_chart(before, after, targets=None):
    keys = ["gdp", "inflation", "unemployment", "policy_rate"]
    chart_rows = []
    for key in keys:
        after_key = "final_policy_rate" if key == "policy_rate" else key
        chart_rows.append({"항목": label_for_key(key), "구분": "Before", "값": float(before.get(key, 0.0))})
        chart_rows.append({"항목": label_for_key(key), "구분": "After", "값": float(after.get(after_key, after.get(key, 0.0)))})
        if targets and key in targets:
            chart_rows.append({"항목": label_for_key(key), "구분": "Target", "값": float(targets[key])})

    chart_df = pd.DataFrame(chart_rows)
    fig, ax = plt.subplots(figsize=(9, 4))
    pivot = chart_df.pivot(index="항목", columns="구분", values="값")
    pivot.plot(kind="bar", ax=ax)
    ax.set_ylabel("값")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    st.pyplot(fig)


def main():
    initialize_session()
    if st.session_state.page == "game":
        render_game_mode()
    elif st.session_state.page == "simulation":
        render_simulation_mode()
    else:
        render_home()


if __name__ == "__main__":
    main()
