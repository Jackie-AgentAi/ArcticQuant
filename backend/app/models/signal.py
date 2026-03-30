from sqlalchemy import Column, String, Integer, Numeric, DateTime, Boolean, Text, JSON, Index
from datetime import datetime
from .base import Base


class AISignal(Base):
    __tablename__ = "ai_signals"
    __table_args__ = (
        Index("idx_signal_code_time", "code", "created_at"),
        Index("idx_signal_type", "signal_type"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    code = Column(String(10), nullable=False)

    signal_type = Column(String(20), nullable=False)
    signal_strength = Column(Numeric(5, 2))

    factor_score = Column(Numeric(5, 4))
    factor_confidence = Column(Numeric(5, 4))
    factor_details = Column(JSON)

    lstm_prediction = Column(Integer)
    lstm_prob = Column(JSON)
    lstm_confidence = Column(Numeric(5, 4))

    sentiment_score = Column(Numeric(5, 4))
    sentiment_count = Column(Integer)
    sentiment_details = Column(JSON)

    consensus_score = Column(Numeric(5, 4))
    consensus_method = Column(String(20))

    is_executed = Column(Boolean, default=False)
    executed_at = Column(DateTime)
    executed_price = Column(Numeric(10, 2))

    risk_level = Column(String(10))
    position_suggestion = Column(Numeric(5, 4))

    notes = Column(Text)


class AgentLog(Base):
    __tablename__ = "agent_logs"
    __table_args__ = (
        Index("idx_agent_log_time", "created_at"),
        Index("idx_agent_log_agent", "agent_id"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    agent_id = Column(String(50), nullable=False)
    agent_type = Column(String(50), nullable=False)

    message_type = Column(String(20))
    payload = Column(JSON)

    processing_time_ms = Column(Integer)
    status = Column(String(20))
    error_message = Column(Text)


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_type = Column(String(50), nullable=False)
    version = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    model_path = Column(String(255))
    config = Column(JSON)

    train_start_date = Column(DateTime)
    train_end_date = Column(DateTime)
    train_samples = Column(Integer)

    metrics = Column(JSON)

    is_active = Column(Boolean, default=False)
    notes = Column(Text)
