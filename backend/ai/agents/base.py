"""
AI Agent 基类
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
import pandas as pd
from pydantic import BaseModel


class AgentSignal(BaseModel):
    code: str
    score: float  # 0-1 或 -1~1
    confidence: float  # 0-1
    recommendation: str  # BUY, SELL, HOLD
    details: Dict[str, Any]


class BaseAgent(ABC):
    """
    AI Agent 基类。
    每个 Agent 负责特定的分析维度。
    """

    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.config = config or {}
        self.is_ready = False

    @abstractmethod
    async def initialize(self) -> bool:
        """初始化模型和资源"""
        pass

    @abstractmethod
    async def analyze(self, code: str, data: Optional[pd.DataFrame] = None) -> AgentSignal:
        """分析特定股票并返回信号"""
        pass

    @abstractmethod
    async def batch_analyze(self, codes: List[str]) -> List[AgentSignal]:
        """批量分析"""
        pass
