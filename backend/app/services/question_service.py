class QuestionClassifier:
    def classify(self, question: str, symbols: list[str]) -> dict:
        normalized = question.lower()
        if any(keyword in normalized for keyword in ["估值", "价值", "fundamental", "基本面"]):
            intent = "valuation"
        elif any(keyword in normalized for keyword in ["交易", "买入", "卖出", "仓位", "止损"]):
            intent = "execution"
        else:
            intent = "composite-analysis"

        if any(keyword in normalized for keyword in ["季度", "一季", "3个月", "quarter"]):
            horizon = "quarterly"
        elif any(keyword in normalized for keyword in ["年", "长期", "annual", "long-term"]):
            horizon = "annual"
        else:
            horizon = "swing"

        tasks = [
            "question-identification",
            "hybrid-retrieval",
            "tool-augmentation",
            "multi-agent-synthesis",
            "loop-validation",
        ]
        if any(keyword in normalized for keyword in ["风险", "risk", "波动"]):
            tasks.append("risk-escalation")

        style = "balanced"
        if any(keyword in normalized for keyword in ["激进", "进攻", "aggressive"]):
            style = "aggressive"
        elif any(keyword in normalized for keyword in ["保守", "稳健", "defensive"]):
            style = "defensive"

        market_scope = "single-name" if len(symbols) == 1 else "basket"
        return {
            "intent": intent,
            "market_scope": market_scope,
            "horizon": horizon,
            "style": style,
            "tasks": tasks,
        }


question_classifier = QuestionClassifier()
