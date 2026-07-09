"""
Common helper functions.

Keep small shared utilities here so future modules can reuse them without
copying code.
"""

from pathlib import Path


def clamp(value: float, lower: float, upper: float) -> float:
    """Limit a value so it remains between lower and upper."""

    return min(max(value, lower), upper)


def to_percent(value: float) -> float:
    """Convert a decimal rate to percent units."""

    return value * 100


def ensure_folder(path: str) -> Path:
    """Create a folder if it does not already exist."""

    folder = Path(path)
    folder.mkdir(parents=True, exist_ok=True)
    return folder
