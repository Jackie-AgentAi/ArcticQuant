"""
多因子选股 Agent 实现
"""

from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
import logging

from .base import BaseAgent, AgentSignal
from ..xgboost.model import XGBoostModel
from backend.data.factors.technical import TechnicalFactors

logger = logging.getLogger(__name__)


class FactorAgent(BaseAgent):
    """
    基于 XGBoost 的多因子选股 Agent
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("FactorAgent", config)
        self.model = XGBoostModel(config.get("model_params")) if config else XGBoostModel()
        self.model_path = (
            config.get("model_path", "data/models/xgboost_factor.joblib")
            if config
            else "data/models/xgboost_factor.joblib"
        )

    async def initialize(self) -> bool:
        """加载训练好的模型"""
        try:
            self.model.load(self.model_path)
            self.is_ready = True
            logger.info("FactorAgent 初始化完成")
            return True
        except Exception as e:
            logger.error(f"FactorAgent 初始化失败: {e}")
            return False

    async def analyze(self, code: str, data: Optional[pd.DataFrame] = None) -> AgentSignal:
        """
        分析单只股票
        """
        if not self.is_ready:
            await self.initialize()

        if data is None or data.empty:
            return self._empty_signal(code, "数据不足")

        # 1. 计算技术指标因子 (基本面因子应预先计算好)
        df_with_factors = TechnicalFactors.add_all_indicators(data)

        # 2. 取最近的一行数据进行预测
        latest_data = df_with_factors.iloc[[-1]]

        # 3. 模型推理
        try:
            score = self.model.predict(latest_data)[0]
            confidence = float(score) if score > 0.5 else float(1 - score)

            recommendation = "BUY" if score > 0.7 else ("SELL" if score < 0.3 else "HOLD")

            return AgentSignal(
                code=code,
                score=float(score),
                confidence=confidence,
                recommendation=recommendation,
                details={"model": "XGBoost", "features_count": len(self.model.features)},
            )
        except Exception as e:
            logger.error(f"FactorAgent 预测失败 {code}: {e}")
            return self._empty_signal(code, str(e))

    async def batch_analyze(self, codes: List[str]) -> List[AgentSignal]:
        # 实际生产中应并行或批量从数据库读取数据
        signals = []
        for code in codes:
            # 这里简化处理，实际应调用 data_service
            sig = await self.analyze(code)
            signals.append(sig)
        return signals

    def _empty_signal(self, code: str, reason: str) -> AgentSignal:
        return AgentSignal(
            code=code, score=0.5, confidence=0.0, recommendation="HOLD", details={"error": reason}
        )
