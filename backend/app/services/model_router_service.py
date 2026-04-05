class ModelRouter:
    def choose_routes(self, question_profile: dict) -> list[dict]:
        horizon = question_profile["horizon"]
        intent = question_profile["intent"]

        deep_reasoning = "high" if horizon in {"quarterly", "annual"} else "medium"
        fast_reasoning = "medium"

        routes = [
            {
                "role": "planner",
                "provider": "OpenAI",
                "model": "gpt-5.4",
                "reasoning_depth": deep_reasoning,
                "rationale": "负责复杂问题拆解、任务编排与最终一致性控制。",
            },
            {
                "role": "research",
                "provider": "Qwen",
                "model": "qwen-max",
                "reasoning_depth": fast_reasoning,
                "rationale": "适合中文证券文本理解、公告摘要和舆情归并。",
            },
            {
                "role": "risk",
                "provider": "DeepSeek",
                "model": "deepseek-chat",
                "reasoning_depth": deep_reasoning,
                "rationale": "负责情景推演、反例构造和风控约束输出。",
            },
        ]
        if intent == "execution":
            routes.append(
                {
                    "role": "execution",
                    "provider": "OpenAI",
                    "model": "gpt-5.4-mini",
                    "reasoning_depth": "medium",
                    "rationale": "负责生成更稳定的仓位和交易计划建议。",
                }
            )
        return routes


model_router = ModelRouter()
