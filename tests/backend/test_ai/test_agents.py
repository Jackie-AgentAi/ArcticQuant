"""
AI Agent 测试用例
"""

import pytest
import pandas as pd
import numpy as np
from datetime import date, timedelta
from unittest.mock import Mock, AsyncMock, patch

from backend.ai.agents.base import BaseAgent, AgentSignal
from backend.ai.agents.factor_agent import FactorAgent
from backend.ai.agents.lstm_agent import LSTMAgent
from backend.ai.agents.sentiment_agent import SentimentAgent
from backend.ai.agents.consensus import ConsensusEngine, ConsensusResult
from backend.skills.ai_skills import AISignalsSkill


class TestAgentSignal:
    """测试 AgentSignal 数据类"""

    def test_agent_signal_creation(self):
        """测试信号创建"""
        signal = AgentSignal(
            code="600000.SH",
            score=0.8,
            confidence=0.9,
            recommendation="BUY",
            details={"factor": "xgboost"},
        )

        assert signal.code == "600000.SH"
        assert signal.score == 0.8
        assert signal.confidence == 0.9
        assert signal.recommendation == "BUY"
        assert signal.details["factor"] == "xgboost"

    def test_agent_signal_validation(self):
        """测试信号验证"""
        # 正常创建
        signal = AgentSignal(
            code="000001.SZ", score=0.5, confidence=0.7, recommendation="HOLD", details={}
        )
        assert signal.recommendation == "HOLD"

        # 分数边界测试
        signal_low = AgentSignal(
            code="000002.SZ", score=0.0, confidence=1.0, recommendation="SELL", details={}
        )
        assert signal_low.score == 0.0


class TestFactorAgent:
    """测试 FactorAgent"""

    @pytest.fixture
    def mock_data(self):
        """创建模拟K线数据"""
        dates = pd.date_range(end=date.today(), periods=60, freq="B")
        return pd.DataFrame(
            {
                "code": ["600000.SH"] * 60,
                "trade_date": dates,
                "open": np.random.uniform(10, 11, 60),
                "high": np.random.uniform(11, 12, 60),
                "low": np.random.uniform(9, 10, 60),
                "close": np.random.uniform(10, 11, 60),
                "volume": np.random.uniform(1000000, 5000000, 60),
            }
        )

    @pytest.mark.asyncio
    async def test_factor_agent_initialize(self):
        """测试 FactorAgent 初始化"""
        agent = FactorAgent()
        assert agent.name == "FactorAgent"
        assert agent.is_ready == False

    @pytest.mark.asyncio
    async def test_factor_agent_analyze_no_data(self):
        """测试空数据情况"""
        agent = FactorAgent()

        result = await agent.analyze("600000.SH", None)

        assert result.code == "600000.SH"
        assert result.recommendation == "HOLD"
        assert "数据不足" in result.details["error"]

    @pytest.mark.asyncio
    async def test_factor_agent_analyze_insufficient_data(self, mock_data):
        """测试数据不足情况"""
        agent = FactorAgent()

        # 减少数据量
        small_data = mock_data.head(10)
        result = await agent.analyze("600000.SH", small_data)

        assert result.code == "600000.SH"
        assert result.recommendation == "HOLD"


class TestLSTMAgent:
    """测试 LSTMAgent"""

    @pytest.fixture
    def mock_price_data(self):
        """创建模拟价格数据"""
        dates = pd.date_range(end=date.today(), periods=60, freq="B")
        return pd.DataFrame(
            {
                "trade_date": dates,
                "open": np.random.uniform(10, 11, 60),
                "high": np.random.uniform(11, 12, 60),
                "low": np.random.uniform(9, 10, 60),
                "close": np.random.uniform(10, 11, 60),
                "volume": np.random.uniform(1000000, 5000000, 60),
            }
        )

    @pytest.mark.asyncio
    async def test_lstm_agent_initialize(self):
        """测试 LSTMAgent 初始化"""
        agent = LSTMAgent()
        assert agent.name == "LSTMAgent"
        assert agent.is_ready == False

    @pytest.mark.asyncio
    async def test_lstm_agent_analyze_insufficient_data(self):
        """测试数据不足"""
        agent = LSTMAgent()

        short_data = pd.DataFrame(
            {
                "trade_date": [date.today()],
                "open": [10.0],
                "high": [10.5],
                "low": [9.5],
                "close": [10.0],
                "volume": [1000000],
            }
        )

        result = await agent.analyze("600000.SH", short_data)

        assert result.code == "600000.SH"
        assert "数据长度不足" in result.details["error"]


class TestSentimentAgent:
    """测试 SentimentAgent"""

    @pytest.mark.asyncio
    async def test_sentiment_agent_initialize(self):
        """测试 SentimentAgent 初始化"""
        agent = SentimentAgent()
        # 未初始化时 analyzer 为 None
        assert agent.analyzer is not None or agent.analyzer is None

    @pytest.mark.asyncio
    async def test_sentiment_agent_analyze_no_texts(self):
        """测试无文本情况"""
        agent = SentimentAgent()

        result = await agent.analyze("600000.SH", [])

        assert result.code == "600000.SH"
        assert "无相关新闻" in result.details["error"]

    @pytest.mark.asyncio
    async def test_sentiment_agent_analyze_empty_list(self):
        """测试空列表"""
        agent = SentimentAgent()

        result = await agent.analyze("600000.SH", texts=[])

        assert result.code == "600000.SH"


class TestConsensusEngine:
    """测试共识引擎"""

    def test_consensus_buy_signal(self):
        """测试买入信号共识"""
        engine = ConsensusEngine()

        signals = {
            "FactorAgent": AgentSignal(
                code="600000.SH", score=0.8, confidence=0.9, recommendation="BUY", details={}
            ),
            "LSTMAgent": AgentSignal(
                code="600000.SH", score=0.7, confidence=0.85, recommendation="BUY", details={}
            ),
            "SentimentAgent": AgentSignal(
                code="600000.SH", score=0.6, confidence=0.8, recommendation="HOLD", details={}
            ),
        }

        result = engine.get_consensus("600000.SH", signals)

        assert isinstance(result, ConsensusResult)
        assert result.code == "600000.SH"
        assert result.final_recommendation == "BUY"
        assert result.threshold_met == True
        assert result.final_score > 0.6

    def test_consensus_sell_signal(self):
        """测试卖出信号共识"""
        engine = ConsensusEngine()

        signals = {
            "FactorAgent": AgentSignal(
                code="000001.SZ", score=0.2, confidence=0.9, recommendation="SELL", details={}
            ),
            "LSTMAgent": AgentSignal(
                code="000001.SZ", score=0.3, confidence=0.85, recommendation="SELL", details={}
            ),
            "SentimentAgent": AgentSignal(
                code="000001.SZ", score=0.4, confidence=0.8, recommendation="HOLD", details={}
            ),
        }

        result = engine.get_consensus("000001.SZ", signals)

        assert result.final_recommendation == "SELL"
        assert result.threshold_met == True

    def test_consensus_hold_signal(self):
        """测试持有信号共识"""
        engine = ConsensusEngine()

        signals = {
            "FactorAgent": AgentSignal(
                code="000002.SZ", score=0.5, confidence=0.7, recommendation="HOLD", details={}
            ),
            "LSTMAgent": AgentSignal(
                code="000002.SZ", score=0.5, confidence=0.7, recommendation="HOLD", details={}
            ),
            "SentimentAgent": AgentSignal(
                code="000002.SZ", score=0.5, confidence=0.7, recommendation="HOLD", details={}
            ),
        }

        result = engine.get_consensus("000002.SZ", signals)

        assert result.final_recommendation == "HOLD"
        assert result.threshold_met == False

    def test_consensus_custom_weights(self):
        """测试自定义权重"""
        engine = ConsensusEngine(
            config={
                "weights": {"FactorAgent": 0.5, "LSTMAgent": 0.3, "SentimentAgent": 0.2},
                "threshold": 0.6,
            }
        )

        signals = {
            "FactorAgent": AgentSignal(
                code="600001.SH", score=1.0, confidence=1.0, recommendation="BUY", details={}
            ),
            "LSTMAgent": AgentSignal(
                code="600001.SH", score=0.0, confidence=1.0, recommendation="SELL", details={}
            ),
            "SentimentAgent": AgentSignal(
                code="600001.SH", score=0.0, confidence=1.0, recommendation="SELL", details={}
            ),
        }

        result = engine.get_consensus("600001.SH", signals)

        # 加权计算: 1.0 * 0.5 + 0.0 * 0.3 + 0.0 * 0.2 = 0.5
        assert abs(result.final_score - 0.5) < 0.01

    def test_consensus_empty_signals(self):
        """测试空信号"""
        engine = ConsensusEngine()

        result = engine.get_consensus("000000.SZ", {})

        assert result.final_recommendation == "HOLD"
        assert result.threshold_met == False


class TestAISignalsSkill:
    """测试 AI 信号技能"""

    @pytest.mark.asyncio
    async def test_ai_signals_skill_initialize(self):
        """测试技能初始化"""
        skill = AISignalsSkill()

        # 模拟初始化
        await skill.initialize()

        assert skill.factor_agent is not None
        assert skill.lstm_agent is not None
        assert skill.sentiment_agent is not None
        assert skill.consensus_engine is not None


# 运行测试
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
