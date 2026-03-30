"""
测试共识引擎
"""

import pytest
from datetime import datetime

from backend.ai.agents.base import AgentSignal
from backend.ai.agents.consensus import ConsensusEngine, ConsensusResult


def test_consensus_engine_basic():
    """测试基本共识计算"""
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
    assert result.confidence > 0.8


def test_consensus_sell_signal():
    """测试卖出信号"""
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


def test_consensus_hold_signal():
    """测试持有信号"""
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


def test_consensus_weighted_calculation():
    """测试加权计算"""
    engine = ConsensusEngine(
        config={
            "weights": {"FactorAgent": 0.5, "LSTMAgent": 0.3, "SentimentAgent": 0.2},
            "threshold": 0.6,
        }
    )

    signals = {
        "FactorAgent": AgentSignal(
            code="600001.SH",
            score=1.0,  # 权重 0.5
            confidence=1.0,
            recommendation="BUY",
            details={},
        ),
        "LSTMAgent": AgentSignal(
            code="600001.SH",
            score=0.0,  # 权重 0.3
            confidence=1.0,
            recommendation="SELL",
            details={},
        ),
        "SentimentAgent": AgentSignal(
            code="600001.SH",
            score=0.0,  # 权重 0.2
            confidence=1.0,
            recommendation="SELL",
            details={},
        ),
    }

    result = engine.get_consensus("600001.SH", signals)

    # 加权计算: 1.0 * 0.5 + 0.0 * 0.3 + 0.0 * 0.2 = 0.5
    expected_score = 0.5
    assert abs(result.final_score - expected_score) < 0.01


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
