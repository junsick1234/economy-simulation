"""Human-readable result interpreter for next-quarter prediction."""


class ResultInterpreter:
    def format_prediction_result(self, state):
        return "\n".join([
            "===== 다음 분기 경제 예측 결과 =====",
            "",
            f"GDP (국내총생산): {state.get('gdp', 0):.2f}",
            f"Potential GDP (잠재 GDP): {state.get('potential_gdp', 0):.2f}",
            f"Output Gap (산출갭): {state.get('output_gap', 0):.2f}%",
            f"Inflation (물가상승률): {state.get('inflation', 0):.2f}%",
            f"Expected Inflation (기대 인플레이션): {state.get('expected_inflation', 0):.2f}%",
            f"Policy Rate (최종 기준금리): {state.get('final_policy_rate', state.get('policy_rate', 0)):.2f}%",
            f"Policy Rate Change (기준금리 변화): {state.get('policy_rate_change', 0):+.2f}%p",
            f"Unemployment (실업률): {state.get('unemployment', 0):.2f}%",
            f"Recession Probability (경기침체 확률): {state.get('recession_probability', 0) * 100:.1f}%",
            f"Inflation Risk Probability (인플레이션 위험 확률): {state.get('inflation_risk_probability', 0) * 100:.1f}%",
            f"Financial Instability Probability (금융불안 확률): {state.get('financial_instability_probability', 0) * 100:.1f}%",
            "",
            "===== 다음 분기 예측값 =====",
            "",
            f"Next Quarter GDP: {state.get('next_quarter_gdp', 0):.2f}",
            f"Next Quarter Inflation: {state.get('next_quarter_inflation', 0):.2f}%",
            f"Next Quarter Policy Rate: {state.get('next_quarter_policy_rate', 0):.2f}%",
            f"Next Quarter Unemployment: {state.get('next_quarter_unemployment', 0):.2f}%",
            "",
            "===== 경제 해석 =====",
            "",
            self.interpret_prediction(state),
        ])

    def interpret_prediction(self, state):
        messages = []
        active_shocks = state.get("active_shocks", {}) or {}
        gdp = float(state.get("gdp", 0.0))
        previous_gdp = float(state.get("previous_gdp", gdp))
        output_gap = float(state.get("output_gap", 0.0))
        inflation = float(state.get("inflation", 0.0))
        target = float(state.get("target_inflation", 2.0))
        unemployment = float(state.get("unemployment", 0.0))
        natural = float(state.get("natural_unemployment", 4.0))

        if gdp >= previous_gdp:
            messages.append("GDP는 이전 기준보다 개선되었습니다.")
        else:
            messages.append("GDP는 이전 기준보다 낮아졌습니다.")

        if output_gap < -0.1:
            messages.append("산출갭이 음수이므로 경제가 잠재 수준보다 낮고, 실업률 상승 압력이 있습니다.")
        elif output_gap > 0.1:
            messages.append("산출갭이 양수이므로 경제가 잠재 수준을 웃돌며 과열 압력이 있습니다.")
        else:
            messages.append("산출갭은 잠재 수준 근처에 머물고 있습니다.")

        messages.extend(self.explain_active_shocks(active_shocks))

        if inflation > target:
            messages.append("물가상승률은 목표 물가보다 높아 인플레이션 위험이 남아 있습니다.")
        else:
            messages.append("물가상승률은 목표 물가보다 낮거나 비슷해 전반적인 물가 압력은 제한적입니다.")

        if unemployment > natural:
            messages.append("실업률이 자연실업률보다 높아 고용시장 불안이 존재합니다.")
        else:
            messages.append("실업률이 자연실업률보다 낮거나 비슷해 고용시장은 비교적 안정적입니다.")

        change = float(state.get("policy_rate_change", 0.0))
        if change > 0:
            messages.append("기준금리는 인상 압력을 반영했지만 급격한 변동을 피하도록 완만하게 조정되었습니다.")
        elif change < 0:
            messages.append("기준금리는 인하 압력을 반영했지만 급격한 변동을 피하도록 완만하게 조정되었습니다.")
        else:
            messages.append("기준금리는 큰 변화 없이 중립에 가깝게 유지되었습니다.")

        return "\n".join(messages)

    def explain_active_shocks(self, active_shocks):
        explanations = []

        war_risk = float(active_shocks.get("war_risk", 0.0))
        oil_price_shock = float(active_shocks.get("oil_price_shock", 0.0))
        exchange_rate_pressure = float(active_shocks.get("exchange_rate_pressure", 0.0))
        disease_spread = float(active_shocks.get("disease_spread", 0.0))
        population_decline = float(active_shocks.get("population_decline", 0.0))
        housing_price_growth = float(active_shocks.get("housing_price_growth", 0.0))
        demand_shock = float(active_shocks.get("demand_shock", 0.0))
        supply_shock = float(active_shocks.get("supply_shock", 0.0))
        productivity_shock = float(active_shocks.get("productivity_shock", 0.0))

        if war_risk > 0:
            explanations.append("전쟁 위험은 투자와 소비 심리를 위축시키고 물가 불안을 높이는 방향으로 작용했습니다.")
        if oil_price_shock > 0:
            explanations.append("유가 충격은 생산비용과 운송비를 높여 물가상승 압력으로 작용했습니다.")
        if exchange_rate_pressure > 0:
            explanations.append("환율 압력은 수입물가를 높여 물가상승 압력으로 작용할 수 있습니다.")
        if disease_spread > 0:
            explanations.append("감염병 확산은 소비와 생산활동을 위축시켜 GDP에 하방 압력으로 작용했습니다.")
        if population_decline > 0:
            explanations.append("인구 감소는 노동공급과 장기 수요를 약화시켜 잠재 GDP에 부담으로 작용했습니다.")
        if housing_price_growth > 0:
            explanations.append("주택가격 상승은 자산효과를 통해 소비를 일부 늘릴 수 있지만, 동시에 금융불안 가능성을 높일 수 있습니다.")

        if demand_shock > 0:
            explanations.append("양의 수요충격은 총수요를 확대하여 GDP와 물가를 끌어올리는 방향으로 작용했습니다.")
        elif demand_shock < 0:
            explanations.append("음의 수요충격은 총수요를 위축시켜 GDP와 물가에 하방 압력으로 작용했습니다.")

        if supply_shock > 0:
            explanations.append("공급충격은 생산비용을 높여 물가상승 압력으로 작용하고 GDP에는 하방 압력을 줄 수 있습니다.")
        elif supply_shock < 0:
            explanations.append("공급 여건 개선은 생산비용을 낮춰 물가 압력을 완화하고 GDP에 긍정적으로 작용할 수 있습니다.")

        if productivity_shock > 0:
            explanations.append("생산성 향상은 GDP를 높이고 물가 압력을 완화하는 방향으로 작용했습니다.")
        elif productivity_shock < 0:
            explanations.append("생산성 악화는 GDP를 낮추고 물가 압력을 높이는 방향으로 작용했습니다.")

        return explanations
