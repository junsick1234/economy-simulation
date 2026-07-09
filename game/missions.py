"""Policy game missions."""


class MissionBook:
    """Store future policy-game missions."""

    def list_missions(self) -> list[str]:
        return [
            "유가폭등으로 인플레이션이 급등했다. 12개월 안에 물가를 안정시키되 실업률을 7% 이하로 유지하라.",
            "환율 압박이 발생했다. 물가와 순수출을 함께 안정시켜라.",
        ]
