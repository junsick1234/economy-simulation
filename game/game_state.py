"""Game state placeholder."""

from dataclasses import dataclass


@dataclass
class GameState:
    """Track the current policy game state."""

    mission_name: str = "기본 미션"
    month: int = 0
    score: int = 0
