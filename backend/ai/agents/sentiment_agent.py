"""
情绪分析 Agent 实现
"""

from typing import List, Dict, Any, Optional
import pandas as pd
import logging

from .base import BaseAgent, AgentSignal
from ..sentiment.analyzer import SentimentAnalyzer

logger = logging.getLogger(__name__)


class SentimentAgent(BaseAgent):
    """
    基于 FinBERT 的舆情分析 Agent
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("SentimentAgent", config)
        self.analyzer = SentimentAnalyzer(
            config.get("model_name", "valuesimplex-ai-lab/FinBERT2")
            if config
            else "valuesimplex-ai-lab/FinBERT2"
        )

    async def initialize(self) -> bool:
        return self.analyzer.initialize()

    async def analyze(self, code: str, texts: Optional[List[str]] = None) -> AgentSignal:
        """
        分析特定股票的相关新闻情绪
        """
        if not self.is_ready:
            await self.initialize()

        if not texts:
            # 实际中这里应调用 news_service 从 MongoDB 获取最新新闻
            return self._empty_signal(code, "无相关新闻")

        # 对文本进行聚合评分
        agg_result = self.analyzer.get_aggregate_score(texts)

        # score 是 [-1, 1]，我们需要将其映射到 [0, 1] 供共识引擎使用
        # -1 -> 0.0, 0 -> 0.5, 1 -> 1.0
        normalized_score = (agg_result["score"] + 1) / 2

        recommendation = (
            "BUY" if normalized_score > 0.6 else ("SELL" if normalized_score < 0.4 else "HOLD")
        )

        return AgentSignal(
            code=code,
            score=normalized_score,
            confidence=agg_result["confidence"],
            recommendation=recommendation,
            details={
                "news_count": agg_result["count"],
                "raw_sentiment": agg_result["score"],
                "top_news": agg_result["details"],
            },
        )

    async def batch_analyze(self, codes: List[str]) -> List[AgentSignal]:
        signals = []
        for code in codes:
            # 这里应批量获取新闻
            sig = await self.analyze(code)
            signals.append(sig)
        return signals

    def _empty_signal(self, code: str, reason: str) -> AgentSignal:
        return AgentSignal(
            code=code, score=0.5, confidence=0.0, recommendation="HOLD", details={"error": reason}
        )
