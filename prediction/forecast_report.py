"""Forecast report placeholder."""


class ForecastReport:
    """Future report generator for forecast_report.txt."""

    def build(self, forecast_text: str) -> str:
        return f"Forecast Report\n\n{forecast_text}"
