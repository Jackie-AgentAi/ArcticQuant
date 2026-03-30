"""
多代理共识决策引擎实现
"""

from typing import List, Dict, Any, Optional
import logging
from pydantic import BaseModel

from .base import AgentSignal

logger = logging.getLogger(__name__)


class ConsensusResult(BaseModel):
    code: str
    final_score: float
    final_recommendation: str
    confidence: float
    agent_signals: Dict[str, AgentSignal]
    threshold_met: bool


class ConsensusEngine:
    """
    共识决策引擎，通过加权投票聚合多个 Agent 的信号
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {
            "weights": {"FactorAgent": 0.35, "LSTMAgent": 0.35, "SentimentAgent": 0.30},
            "threshold": 0.6,  # 信号触发阈值
        }
        self.weights = self.config["weights"]
        self.threshold = self.config["threshold"]

    def get_consensus(self, code: str, signals: Dict[str, AgentSignal]) -> ConsensusResult:
        """
        计算共识结果
        """
        total_weight = 0.0
        weighted_score = 0.0
        avg_confidence = 0.0

        present_agents = []
        for agent_name, signal in signals.items():
            if agent_name in self.weights:
                weight = self.weights[agent_name]
                weighted_score += signal.score * weight
                avg_confidence += signal.confidence * weight
                total_weight += weight
                present_agents.append(agent_name)

        if total_weight == 0:
            return self._empty_result(code, signals)

        # 归一化得分 (以防某些 Agent 缺失)
        final_score = weighted_score / total_weight
        final_confidence = avg_confidence / total_weight

        # 决定最终建议
        # 基于 score (0-1)
        # > 0.6 认为是买入信号强度足够
        threshold_met = final_score >= self.threshold or final_score <= (1 - self.threshold)

        if final_score >= self.threshold:
            final_recommendation = "BUY"
        elif final_score <= (1 - self.threshold):
            final_recommendation = "SELL"
        else:
            final_recommendation = "HOLD"

        return ConsensusResult(
            code=code,
            final_score=float(final_score),
            final_recommendation=final_recommendation,
            confidence=float(final_confidence),
            agent_signals=signals,
            threshold_met=threshold_met,
        )

    def _empty_result(self, code: str, signals: Dict[str, AgentSignal]) -> ConsensusResult:
        return ConsensusResult(
            code=code,
            final_score=0.5,
            final_recommendation="HOLD",
            confidence=0.0,
            agent_signals=signals,
            threshold_met=False,
        )
