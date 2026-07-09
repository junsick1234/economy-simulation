"""Compatibility wrapper for Streamlit Community Cloud deployments.

The main game engine lives in ``game/game_engine.py``.  This root-level module
keeps imports working when a deployment expects ``game_engine.py`` at the
project root.
"""

from game.game_engine import *  # noqa: F401,F403
