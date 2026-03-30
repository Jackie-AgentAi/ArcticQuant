from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from decimal import Decimal


class AISignalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    code: str
    signal_type: str
    signal_strength: Optional[Decimal] = None

    factor_score: Optional[Decimal] = None
    factor_confidence: Optional[Decimal] = None
    factor_details: Optional[Dict[str, Any]] = None

    lstm_prediction: Optional[int] = None
    lstm_prob: Optional[Dict[str, Any]] = None
    lstm_confidence: Optional[Decimal] = None

    sentiment_score: Optional[Decimal] = None
    sentiment_count: Optional[int] = None

    consensus_score: Optional[Decimal] = None
    consensus_method: Optional[str] = None

    risk_level: Optional[str] = None
    position_suggestion: Optional[Decimal] = None

    is_executed: bool = False


class SignalListResponse(BaseModel):
    total: int
    items: List[AISignalResponse]


class SignalCreate(BaseModel):
    code: str
    signal_type: str
    signal_strength: Optional[Decimal] = None
    factor_score: Optional[Decimal] = None
    lstm_prediction: Optional[int] = None
    sentiment_score: Optional[Decimal] = None
    consensus_score: Optional[Decimal] = None
    risk_level: Optional[str] = None
    position_suggestion: Optional[Decimal] = None
