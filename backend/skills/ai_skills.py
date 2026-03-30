"""
AI 相关技能实现
"""

from typing import List, Dict, Any, Optional
import logging

from .base import BaseSkill
from ..ai.agents.factor_agent import FactorAgent
from ..ai.agents.lstm_agent import LSTMAgent
from ..ai.agents.sentiment_agent import SentimentAgent
from ..ai.agents.consensus import ConsensusEngine

logger = logging.getLogger(__name__)


class AISignalsSkill(BaseSkill):
    """
    生成综合 AI 交易信号的技能
    """

    def __init__(self, name: str = "ai_signals", config: Optional[Dict[str, Any]] = None):
        super().__init__(name, config)
        self.factor_agent = FactorAgent(self.config.get("factor_agent"))
        self.lstm_agent = LSTMAgent(self.config.get("lstm_agent"))
        self.sentiment_agent = SentimentAgent(self.config.get("sentiment_agent"))
        self.consensus_engine = ConsensusEngine(self.config.get("consensus"))

    async def initialize(self):
        """初始化所有 Agent"""
        await self.factor_agent.initialize()
        await self.lstm_agent.initialize()
        await self.sentiment_agent.initialize()

    async def run(
        self, code: str, market_data: Any = None, news_texts: List[str] = None
    ) -> Dict[str, Any]:
        """
        运行 AI 分析流程
        """
        # 1. 各 Agent 独立分析
        factor_sig = await self.factor_agent.analyze(code, market_data)
        lstm_sig = await self.lstm_agent.analyze(code, market_data)
        sentiment_sig = await self.sentiment_agent.analyze(code, news_texts)

        signals = {
            "FactorAgent": factor_sig,
            "LSTMAgent": lstm_sig,
            "SentimentAgent": sentiment_sig,
        }

        # 2. 共识聚合
        consensus = self.consensus_engine.get_consensus(code, signals)

        # 3. 返回结果
        return consensus.dict()
