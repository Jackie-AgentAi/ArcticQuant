"""
LSTM 趋势预测 Agent 实现
"""

from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
import logging
from sklearn.preprocessing import StandardScaler

from .base import BaseAgent, AgentSignal
from ..lstm.model import LSTMModelWrapper

logger = logging.getLogger(__name__)


class LSTMAgent(BaseAgent):
    """
    基于 LSTM 的价格趋势预测 Agent
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("LSTMAgent", config)
        self.model = None
        self.model_path = (
            config.get("model_path", "data/models/lstm_trend.pt")
            if config
            else "data/models/lstm_trend.pt"
        )
        self.seq_length = config.get("sequence_length", 30) if config else 30
        self.scaler = StandardScaler()

    async def initialize(self) -> bool:
        try:
            self.model = LSTMModelWrapper.load(self.model_path)
            self.is_ready = True
            logger.info("LSTMAgent 初始化完成")
            return True
        except Exception as e:
            logger.error(f"LSTMAgent 初始化失败: {e}")
            return False

    async def analyze(self, code: str, data: Optional[pd.DataFrame] = None) -> AgentSignal:
        if not self.is_ready:
            await self.initialize()

        if data is None or len(data) < self.seq_length:
            return self._empty_signal(code, "数据长度不足")

        # 1. 预处理数据 (OHLCV + 技术指标)
        # 假设数据已经包含了必要的特征
        features = ["open", "high", "low", "close", "volume"]
        # 这里应该确保特征与模型训练时一致

        # 2. 准备序列数据
        recent_data = data[features].tail(self.seq_length).values
        # 归一化 (生产环境应使用训练时的 scaler)
        scaled_data = self.scaler.fit_transform(recent_data)
        X = np.expand_dims(scaled_data, axis=0)

        # 3. 推理
        try:
            preds, probs = self.model.predict(X)
            pred_class = int(preds[0])
            prob = probs[0]

            # Mapping: 0: Down, 1: Sideways, 2: Up
            # 将 3 分类结果映射到 0-1 的 score，以便共识引擎处理
            # 2 (Up) -> 1.0, 1 (Sideways) -> 0.5, 0 (Down) -> 0.0
            score_map = {0: 0.0, 1: 0.5, 2: 1.0}
            score = score_map[pred_class]

            recommendation_map = {0: "SELL", 1: "HOLD", 2: "BUY"}

            return AgentSignal(
                code=code,
                score=score,
                confidence=float(prob[pred_class]),
                recommendation=recommendation_map[pred_class],
                details={"probs": prob.tolist(), "class": pred_class},
            )
        except Exception as e:
            logger.error(f"LSTMAgent 预测失败 {code}: {e}")
            return self._empty_signal(code, str(e))

    async def batch_analyze(self, codes: List[str]) -> List[AgentSignal]:
        signals = []
        for code in codes:
            sig = await self.analyze(code)
            signals.append(sig)
        return signals

    def _empty_signal(self, code: str, reason: str) -> AgentSignal:
        return AgentSignal(
            code=code, score=0.5, confidence=0.0, recommendation="HOLD", details={"error": reason}
        )
