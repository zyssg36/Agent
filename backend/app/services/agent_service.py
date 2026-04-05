import asyncio
from datetime import datetime
from statistics import mean
from uuid import uuid4

from app.core.config import get_settings
from app.schemas.analysis import AnalysisResponse
from app.services.model_router_service import model_router
from app.services.notification_service import notification_broker
from app.services.question_service import question_classifier
from app.services.retrieval_service import retrieval_service


class AgentOrchestrator:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def _publish(self, channel: str, stage: str, message: str, **payload) -> None:
        event = {"stage": stage, "message": message, **payload}
        await notification_broker.publish(channel, event)
        if channel != "analysis":
            await notification_broker.publish("analysis", event)

    async def _fundamental_agent(self, symbol: str, retrievals: list[dict], question_profile: dict) -> dict:
        structured = next(item for item in retrievals if item["source"] == "structured")
        fusion = next(item for item in retrievals if item["source"] == "fusion")
        tone = "更重视盈利质量和估值安全边际" if question_profile["style"] == "defensive" else "愿意接受成长驱动的估值扩张"
        return {
            "agent": "fundamental-analyst",
            "conclusion": f"{symbol} 基本面结论偏正面，{tone}。{structured['summary']} {fusion['summary']}",
            "confidence": round((structured["score"] + fusion["score"]) / 2, 2),
            "references": structured["evidence"] + fusion["evidence"],
        }

    async def _technical_agent(self, symbol: str, retrievals: list[dict]) -> dict:
        tool = next(item for item in retrievals if item["source"] == "tool")
        return {
            "agent": "technical-analyst",
            "conclusion": f"{symbol} 技术面呈中等强度趋势延续状态，适合等待确认后的顺势交易。{tool['summary']}",
            "confidence": tool["score"],
            "references": tool["evidence"],
        }

    async def _sentiment_agent(self, symbol: str, retrievals: list[dict]) -> dict:
        external = next((item for item in retrievals if item["source"] == "external"), None)
        dense = next(item for item in retrievals if item["source"] == "dense")
        references = dense["evidence"]
        summary = dense["summary"]
        confidence = dense["score"]
        if external:
            references = references + external["evidence"]
            summary = f"{dense['summary']} {external['summary']}"
            confidence = round((dense["score"] + external["score"]) / 2, 2)
        return {
            "agent": "sentiment-analyst",
            "conclusion": f"{symbol} 舆情偏暖，但需要警惕短期主题过热带来的回撤。{summary}",
            "confidence": confidence,
            "references": references,
        }

    async def _risk_agent(self, symbol: str, retrievals: list[dict], question_profile: dict) -> dict:
        sparse = next(item for item in retrievals if item["source"] == "sparse")
        tool = next(item for item in retrievals if item["source"] == "tool")
        tail_risk = "执行风险优先级较高" if question_profile["intent"] == "execution" else "业绩兑现风险优先级较高"
        return {
            "agent": "risk-analyst",
            "conclusion": f"{symbol} 风险集中在预期差、波动放大与风格切换。{tail_risk}。{sparse['summary']} {tool['summary']}",
            "confidence": round((sparse["score"] + tool["score"]) / 2, 2),
            "references": sparse["evidence"] + tool["evidence"],
        }

    async def _bull_researcher(self, symbol: str, round_id: int, analyst_outputs: list[dict]) -> str:
        fundamental = next(item for item in analyst_outputs if item["agent"] == "fundamental-analyst")
        technical = next(item for item in analyst_outputs if item["agent"] == "technical-analyst")
        return (
            f"第 {round_id} 轮多头研究员认为 {symbol} 的核心优势在于盈利质量和趋势确认同时存在，"
            f"可以围绕强势回踩分批布局。依据：{fundamental['conclusion']} {technical['conclusion']}"
        )

    async def _bear_researcher(self, symbol: str, round_id: int, analyst_outputs: list[dict]) -> str:
        sentiment = next(item for item in analyst_outputs if item["agent"] == "sentiment-analyst")
        risk = next(item for item in analyst_outputs if item["agent"] == "risk-analyst")
        return (
            f"第 {round_id} 轮空头研究员认为 {symbol} 仍面临估值透支和情绪回摆风险，"
            f"若增量资金不及预期，走势可能快速转弱。依据：{sentiment['conclusion']} {risk['conclusion']}"
        )

    async def _moderate_debate(self, symbol: str, round_id: int, bull_case: str, bear_case: str) -> dict:
        if round_id == 1:
            note = f"{symbol} 首轮讨论尚未形成单边结论，建议继续比较盈利兑现与情绪波动哪一侧更强。"
        else:
            note = f"{symbol} 第二轮后形成有限共识：可以看多，但必须绑定仓位和退出纪律。"
        return {
            "round_id": round_id,
            "bull_case": bull_case,
            "bear_case": bear_case,
            "moderator_note": note,
        }

    async def _risk_committee(self, symbol: str, data_quality: float, analyst_outputs: list[dict]) -> dict:
        avg_confidence = round(mean(item["confidence"] for item in analyst_outputs), 2)
        if data_quality >= 0.84 and avg_confidence >= 0.8:
            action = "build-position"
        elif data_quality >= 0.74:
            action = "watchlist-first"
        else:
            action = "avoid-for-now"
        return {
            "agent": "risk-committee",
            "conclusion": f"{symbol} 风控委员会建议 {action}，依据是数据质量 {data_quality} 与团队平均置信度 {avg_confidence}。",
            "confidence": round((data_quality + avg_confidence) / 2, 2),
            "references": [item["agent"] for item in analyst_outputs],
        }

    async def _spokesperson_agent(
        self,
        symbol: str,
        analyst_outputs: list[dict],
        risk_committee: dict,
        debate_rounds: list[dict],
    ) -> dict:
        avg_confidence = mean(item["confidence"] for item in analyst_outputs + [risk_committee])
        last_note = debate_rounds[-1]["moderator_note"] if debate_rounds else "未触发研究员讨论。"
        return {
            "agent": "team-spokesperson",
            "conclusion": f"{symbol} 综合观点为审慎偏多。{last_note} {risk_committee['conclusion']}",
            "confidence": round(avg_confidence, 2),
            "references": [item["agent"] for item in analyst_outputs] + ["risk-committee"],
        }

    async def _loop_validate(
        self,
        symbol: str,
        spokesperson: dict,
        analyst_outputs: list[dict],
        question_profile: dict,
    ) -> list[dict]:
        loop_checks = []
        baseline = spokesperson["confidence"]
        for iteration in range(1, self.settings.reflection_loops + 1):
            focus = "检查结论与风控是否一致" if iteration == 1 else "检查建议是否超出证据边界"
            drift_score = round(abs(baseline - mean(item["confidence"] for item in analyst_outputs)) / (iteration + 1), 2)
            action = "accept"
            if drift_score > self.settings.loop_consistency_threshold:
                action = "tighten-recommendation"
            if question_profile["style"] == "defensive" and action == "accept":
                action = "keep-defensive-wording"
            loop_checks.append(
                {
                    "iteration": iteration,
                    "focus": focus,
                    "drift_score": drift_score,
                    "action": action,
                }
            )
            await self._publish(
                symbol,
                "reflection",
                f"Loop {iteration}/{self.settings.reflection_loops} 完成，动作={action}",
                symbol=symbol,
                drift_score=drift_score,
            )
        return loop_checks

    def _execution_plan(self, symbol: str, spokesperson: dict, data_quality: float, question_profile: dict) -> dict:
        if spokesperson["confidence"] >= 0.82 and data_quality >= 0.82:
            action = "buy-on-confirmation"
            target_position = "20%-30%"
        elif spokesperson["confidence"] >= 0.74:
            action = "watch-and-scale"
            target_position = "10%-15%"
        else:
            action = "observe-only"
            target_position = "0%-5%"
        if question_profile["style"] == "defensive" and target_position != "0%-5%":
            target_position = "10%-20%"
        return {
            "action": action,
            "target_position": target_position,
            "entry_rules": [
                f"{symbol} 回踩关键均线后量能不失真再介入",
                "若外部舆情与财务更新出现背离，则降低首笔仓位",
            ],
            "exit_rules": [
                "跌破预设止损位或核心逻辑被证伪时退出",
                "若下一次财报确认不及预期，则重新评估持仓",
            ],
            "watch_items": [
                "财报兑现度",
                "行业景气趋势",
                "资金流和波动率变化",
            ],
        }

    async def analyze_symbol(
        self,
        symbol: str,
        question: str,
        question_profile: dict,
        model_routes: list[dict],
        use_external_search: bool = True,
    ) -> dict:
        await self._publish(symbol, "identify", "问题识别完成，进入混合检索阶段。", symbol=symbol)
        retrievals = retrieval_service.retrieve(symbol, question, use_external_search)
        data_quality = retrieval_service.data_quality(retrievals)
        await self._publish(
            symbol,
            "retrieval",
            "混合检索完成，开始多角色分析。",
            symbol=symbol,
            data_quality=data_quality,
        )

        analyst_outputs = list(
            await asyncio.gather(
                self._fundamental_agent(symbol, retrievals, question_profile),
                self._technical_agent(symbol, retrievals),
                self._sentiment_agent(symbol, retrievals),
                self._risk_agent(symbol, retrievals, question_profile),
            )
        )

        debate_rounds = []
        for round_id in range(1, self.settings.max_debate_rounds + 1):
            bull_case, bear_case = await asyncio.gather(
                self._bull_researcher(symbol, round_id, analyst_outputs),
                self._bear_researcher(symbol, round_id, analyst_outputs),
            )
            debate_rounds.append(await self._moderate_debate(symbol, round_id, bull_case, bear_case))
            await self._publish(
                symbol,
                "debate",
                f"研究员讨论第 {round_id} 轮完成。",
                symbol=symbol,
                round_id=round_id,
            )

        risk_committee = await self._risk_committee(symbol, data_quality, analyst_outputs)
        spokesperson = await self._spokesperson_agent(symbol, analyst_outputs, risk_committee, debate_rounds)
        loop_checks = await self._loop_validate(symbol, spokesperson, analyst_outputs, question_profile)
        execution_plan = self._execution_plan(symbol, spokesperson, data_quality, question_profile)

        all_outputs = analyst_outputs + [risk_committee, spokesperson]
        recommendation = execution_plan["action"]
        if any(item["action"] == "tighten-recommendation" for item in loop_checks) and recommendation != "observe-only":
            recommendation = "watch-and-scale"
            execution_plan["action"] = recommendation

        return {
            "symbol": symbol,
            "summary": spokesperson["conclusion"],
            "recommendation": recommendation,
            "confidence": spokesperson["confidence"],
            "risks": [
                "sector beta expansion",
                "earnings miss versus consensus",
                "liquidity compression during volatility events",
            ],
            "data_quality": data_quality,
            "question_profile": question_profile,
            "model_routes": model_routes,
            "debate_rounds": debate_rounds,
            "loop_checks": loop_checks,
            "execution_plan": execution_plan,
            "agent_outputs": all_outputs,
            "retrievals": retrievals,
        }

    async def analyze(self, symbols: list[str], question: str, use_external_search: bool = True) -> AnalysisResponse:
        request_id = uuid4().hex
        question_profile = question_classifier.classify(question, symbols)
        model_routes = model_router.choose_routes(question_profile)
        await self._publish(
            "analysis",
            "planning",
            "问题拆解完成，已分配模型角色与分析任务。",
            request_id=request_id,
            question_profile=question_profile,
        )
        results = await asyncio.gather(
            *[
                self.analyze_symbol(
                    symbol,
                    question,
                    question_profile,
                    model_routes,
                    use_external_search=use_external_search,
                )
                for symbol in symbols
            ]
        )
        await self._publish(
            "analysis",
            "completed",
            "批量分析完成，正在生成统一结构化结果。",
            request_id=request_id,
        )
        overall_recommendation = " | ".join(f"{item['symbol']}:{item['recommendation']}" for item in results)
        return AnalysisResponse(
            request_id=request_id,
            status="completed",
            summary="; ".join(item["summary"] for item in results),
            recommendation=overall_recommendation,
            risks=sorted({risk for item in results for risk in item["risks"]}),
            question_profile=question_profile,
            model_routes=model_routes,
            symbol_analyses=results,
            agent_outputs=[output for item in results for output in item["agent_outputs"]],
            retrievals=[slice_ for item in results for slice_ in item["retrievals"]],
            generated_at=datetime.utcnow(),
        )


agent_orchestrator = AgentOrchestrator()
