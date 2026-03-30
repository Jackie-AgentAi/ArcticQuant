from sqlalchemy import Column, String, Integer, Numeric, DateTime, Boolean, Text, JSON, Enum, Index
from datetime import datetime
import enum
from .base import Base


class OrderDirection(enum.Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(enum.Enum):
    PENDING = "PENDING"
    SUBMITTED = "SUBMITTED"
    PARTIAL_FILLED = "PARTIAL"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        Index("idx_order_code", "code"),
        Index("idx_order_status", "status"),
        Index("idx_order_time", "created_at"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(String(50), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    code = Column(String(10), nullable=False)
    direction = Column(Enum(OrderDirection), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    volume = Column(Integer, nullable=False)
    order_type = Column(String(20), default="LIMIT")

    filled_volume = Column(Integer, default=0)
    filled_amount = Column(Numeric(18, 2), default=0)
    avg_price = Column(Numeric(10, 2))
    commission = Column(Numeric(10, 2), default=0)

    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)

    strategy_name = Column(String(50))
    signal_id = Column(Integer)

    notes = Column(Text)


class Trade(Base):
    __tablename__ = "trades"
    __table_args__ = (
        Index("idx_trade_code", "code"),
        Index("idx_trade_time", "trade_time"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    trade_id = Column(String(50), unique=True, nullable=False)
    order_id = Column(String(50), nullable=False)
    trade_time = Column(DateTime, nullable=False)

    code = Column(String(10), nullable=False)
    direction = Column(Enum(OrderDirection), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    volume = Column(Integer, nullable=False)
    amount = Column(Numeric(18, 2), nullable=False)
    commission = Column(Numeric(10, 2), default=0)
    stamp_duty = Column(Numeric(10, 2), default=0)

    strategy_name = Column(String(50))


class Position(Base):
    __tablename__ = "positions"
    __table_args__ = (Index("idx_position_code", "code"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), unique=True, nullable=False)

    volume = Column(Integer, default=0)
    available_volume = Column(Integer, default=0)
    frozen_volume = Column(Integer, default=0)

    cost_price = Column(Numeric(10, 2))
    current_price = Column(Numeric(10, 2))
    market_value = Column(Numeric(18, 2))
    profit_loss = Column(Numeric(18, 2))
    profit_pct = Column(Numeric(8, 4))

    open_date = Column(DateTime)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    strategy_name = Column(String(50))


class Account(Base):
    __tablename__ = "account"

    id = Column(Integer, primary_key=True, autoincrement=True)

    total_asset = Column(Numeric(18, 2), nullable=False)
    market_value = Column(Numeric(18, 2), default=0)
    available_cash = Column(Numeric(18, 2), nullable=False)
    frozen_cash = Column(Numeric(18, 2), default=0)

    total_profit = Column(Numeric(18, 2), default=0)
    today_profit = Column(Numeric(18, 2), default=0)

    total_commission = Column(Numeric(18, 2), default=0)
    trade_count = Column(Integer, default=0)
    win_count = Column(Integer, default=0)

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DailyPerformance(Base):
    __tablename__ = "daily_performance"
    __table_args__ = (Index("idx_performance_date", "trade_date"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    trade_date = Column(DateTime, unique=True, nullable=False)

    nav = Column(Numeric(10, 6), nullable=False)
    total_nav = Column(Numeric(18, 2), nullable=False)

    daily_return = Column(Numeric(8, 6))
    cumulative_return = Column(Numeric(10, 6))

    benchmark_return = Column(Numeric(8, 6))
    excess_return = Column(Numeric(8, 6))

    trade_count = Column(Integer, default=0)
    win_count = Column(Integer, default=0)
    commission = Column(Numeric(10, 2), default=0)

    position_count = Column(Integer)
    position_ratio = Column(Numeric(5, 4))
