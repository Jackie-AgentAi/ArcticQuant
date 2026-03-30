"""
AI 信号 API 路由
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
import logging

from backend.app.api.v1.deps import get_current_user
from backend.skills.ai_skills import AISignalsSkill
from backend.ai.agents.base import AgentSignal

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI Signals"])

# 缓存 AI 技能实例
_ai_skill = None


def get_ai_skill():
    global _ai_skill
    if _ai_skill is None:
        _ai_skill = AISignalsSkill()
    return _ai_skill


class SignalRequest(BaseModel):
    """信号请求"""

    code: str
    include_news: bool = False


class SignalResponse(BaseModel):
    """信号响应"""

    code: str
    final_score: float
    final_recommendation: str
    confidence: float
    threshold_met: bool
    agents: dict


class BatchSignalRequest(BaseModel):
    """批量信号请求"""

    codes: List[str]


@router.post("/signal", response_model=SignalResponse)
async def get_signal(request: SignalRequest, user=Depends(get_current_user)):
    """
    获取单只股票的 AI 综合信号
    """
    try:
        skill = get_ai_skill()

        # 简化处理，实际应获取真实数据和新闻
        result = await skill.run(
            code=request.code, market_data=None, news_texts=None if not request.include_news else []
        )

        return SignalResponse(
            code=request.code,
            final_score=result["final_score"],
            final_recommendation=result["final_recommendation"],
            confidence=result["confidence"],
            threshold_met=result["threshold_met"],
            agents={
                "factor": {
                    "score": result["agent_signals"]["FactorAgent"].score,
                    "recommendation": result["agent_signals"]["FactorAgent"].recommendation,
                },
                "lstm": {
                    "score": result["agent_signals"]["LSTMAgent"].score,
                    "recommendation": result["agent_signals"]["LSTMAgent"].recommendation,
                },
                "sentiment": {
                    "score": result["agent_signals"]["SentimentAgent"].score,
                    "recommendation": result["agent_signals"]["SentimentAgent"].recommendation,
                },
            },
        )
    except Exception as e:
        logger.error(f"获取信号失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/signals/batch", response_model=List[SignalResponse])
async def get_batch_signals(request: BatchSignalRequest, user=Depends(get_current_user)):
    """
    批量获取多只股票的 AI 信号
    """
    results = []
    skill = get_ai_skill()

    for code in request.codes:
        try:
            result = await skill.run(code=code)
            results.append(
                SignalResponse(
                    code=code,
                    final_score=result["final_score"],
                    final_recommendation=result["final_recommendation"],
                    confidence=result["confidence"],
                    threshold_met=result["threshold_met"],
                    agents={},
                )
            )
        except Exception as e:
            logger.error(f"获取 {code} 信号失败: {e}")

    return results


@router.get("/models/status")
async def get_models_status():
    """
    获取各 AI 模型状态
    """
    return {
        "xgboost_factor": {"status": "ready", "version": "1.0.0", "last_update": "2026-01-22"},
        "lstm_trend": {"status": "ready", "version": "1.0.0", "last_update": "2026-01-22"},
        "finbert_sentiment": {"status": "ready", "version": "1.0.0", "last_update": "2026-01-22"},
    }


@router.post("/models/retrain")
async def retrain_models():
    """
    触发模型重新训练
    """
    # 这里应该触发 Celery 任务
    return {"status": "training_started", "message": "模型训练任务已提交"}
