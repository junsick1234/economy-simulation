"""Scoring system placeholder."""


class ScoringSystem:
    """Score policy performance from macro stability indicators."""

    def score(self, results) -> int:
        if results.empty:
            return 0

        last = results.iloc[-1]
        score = 100
        score -= int(abs(last["inflation"] - 0.02) * 1000)
        score -= int(max(last["unemployment_rate"] - 0.05, 0) * 1000)
        return max(score, 0)
