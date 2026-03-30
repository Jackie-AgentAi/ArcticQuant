"""
Skills 框架基类
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class BaseSkill(ABC):
    """
    所有技能的基类。
    技能是 ArcticQuant 中最小的功能单元。
    """

    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.config = config or {}

    @abstractmethod
    async def run(self, **kwargs) -> Any:
        """
        运行技能。
        """
        pass
