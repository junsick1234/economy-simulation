"""Risk analyzer placeholder."""


class RiskAnalyzer:
    """Analyze recession, inflation, unemployment, and rate risks."""

    def analyze(self, results) -> list[str]:
        if results.empty:
            return ["분석할 결과가 없습니다."]

        last = results.iloc[-1]
        risks = []

        if last["inflation"] > 0.05:
            risks.append("인플레이션 위험이 높습니다.")
        else:
            risks.append("인플레이션 위험은 제한적입니다.")

        if last["unemployment_rate"] > 0.07:
            risks.append("실업률 악화 위험이 있습니다.")
        else:
            risks.append("실업률은 비교적 안정적입니다.")

        if last["output_gap"] < -0.03:
            risks.append("경기침체 위험이 있습니다.")
        else:
            risks.append("경기침체 위험은 크지 않습니다.")

        return risks
