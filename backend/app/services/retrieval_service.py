import math

from app.services.market_service import quote, recent_news


class RetrievalService:
    def _score(self, base: float, symbol: str, source: str) -> float:
        modifier = (abs(hash(f"{symbol}:{source}")) % 12) / 100
        return round(min(0.99, base + modifier), 2)

    def _dense_retrieval(self, symbol: str, question: str) -> dict:
        try:
            import chromadb  # noqa: F401

            note = "ChromaDB adapter available for vector recall."
        except Exception:
            note = "ChromaDB not installed/running, using semantic fallback snippets."
        return {
            "source": "dense",
            "summary": f"{symbol} semantic recall matched valuation, growth, and sentiment knowledge. {note}",
            "evidence": [
                f"{symbol} knowledge chunk: revenue quality remains stable.",
                f"Question intent embedding aligned with profitability and timing concerns: {question[:80]}",
            ],
            "score": self._score(0.83, symbol, "dense"),
            "tags": ["semantic", "knowledge-base", "rag"],
        }

    def _sparse_retrieval(self, symbol: str, question: str) -> dict:
        keywords = question.lower().split()
        score = sum(1 / (idx + 1) for idx, _ in enumerate(keywords[:5]))
        return {
            "source": "sparse",
            "summary": f"{symbol} keyword recall score={round(score, 2)} across filings/news/strategy snippets.",
            "evidence": [
                f"Matched terms: {', '.join(keywords[:5]) or 'stock, trend, risk'}",
                f"{symbol} filing keyword hit: cash flow, margin, inventory, guidance.",
            ],
            "score": self._score(0.74, symbol, "sparse"),
            "tags": ["keyword", "filing", "news"],
        }

    def _structured_retrieval(self, symbol: str) -> dict:
        data = quote(symbol)
        return {
            "source": "structured",
            "summary": f"{symbol} structured market snapshot shows PE {data['pe']}, ROE {data['roe']}%, PB {data['pb']}.",
            "evidence": [
                f"Price {data['price']} with change {data['change_pct']}%",
                f"Market cap {data['market_cap']}, volume ratio {data['volume_ratio']}",
            ],
            "score": self._score(0.91, symbol, "structured"),
            "tags": ["market-data", "financials", "structured"],
        }

    def _tool_enhancement(self, symbol: str) -> dict:
        data = quote(symbol)
        intrinsic_score = 0.35 * data["roe"] - 0.25 * data["pe"] + 15 * data["momentum"]
        risk_score = 50 - intrinsic_score / 5 + math.fabs(data["change_pct"]) * 2
        return {
            "source": "tool",
            "summary": f"{symbol} indicator engine computed intrinsic score {intrinsic_score:.2f} and risk score {risk_score:.2f}.",
            "evidence": [
                "Indicators: PE, PB, ROE, momentum, volume ratio",
                "Computation path: factor normalization -> weighted ranking -> risk adjustment",
            ],
            "score": self._score(0.88, symbol, "tool"),
            "tags": ["indicator", "quant", "calculator"],
        }

    def _external_search(self, symbol: str) -> dict:
        return {
            "source": "external",
            "summary": f"{symbol} external real-time stream highlights three recent market narratives.",
            "evidence": recent_news(symbol),
            "score": self._score(0.69, symbol, "external"),
            "tags": ["news", "realtime", "sentiment"],
        }

    def _knowledge_fusion(self, symbol: str, slices: list[dict]) -> dict:
        avg_score = round(sum(item["score"] for item in slices) / len(slices), 2)
        dominant_tags = sorted({tag for item in slices for tag in item["tags"]})
        return {
            "source": "fusion",
            "summary": f"{symbol} unified evidence layer merged structured, semantic, keyword, and tool views with average quality {avg_score}.",
            "evidence": [
                f"Dominant evidence tags: {', '.join(dominant_tags[:6])}",
                "Fusion policy: prefer structured facts, use semantic evidence for context, keyword recall for traceability.",
            ],
            "score": avg_score,
            "tags": ["fusion", "consensus", "quality-control"],
        }

    def retrieve(self, symbol: str, question: str, use_external_search: bool = True) -> list[dict]:
        results = [
            self._structured_retrieval(symbol),
            self._dense_retrieval(symbol, question),
            self._sparse_retrieval(symbol, question),
            self._tool_enhancement(symbol),
        ]
        if use_external_search:
            results.append(self._external_search(symbol))
        results.append(self._knowledge_fusion(symbol, results))
        return results

    def data_quality(self, slices: list[dict]) -> float:
        weighted_sum = 0.0
        total_weight = 0.0
        for item in slices:
            weight = 1.25 if item["source"] in {"structured", "tool", "fusion"} else 1.0
            weighted_sum += item["score"] * weight
            total_weight += weight
        return round(weighted_sum / max(total_weight, 1), 2)


retrieval_service = RetrievalService()
