from sqlalchemy import Column, String, Date, Integer, Numeric, DateTime, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base, TimestampMixin


class StockInfo(Base, TimestampMixin):
    __tablename__ = "stock_info"

    code = Column(String(10), primary_key=True)
    name = Column(String(50), nullable=False)
    market = Column(String(10), nullable=False)
    industry = Column(String(50))
    sector = Column(String(50))
    list_date = Column(Date)
    delist_date = Column(Date)
    status = Column(String(10), default="ACTIVE")
    is_st = Column(Boolean, default=False)
    is_hs300 = Column(Boolean, default=False)
    is_zz500 = Column(Boolean, default=False)
    total_share = Column(Numeric(18, 2))
    float_share = Column(Numeric(18, 2))

    daily_klines = relationship("DailyKline", back_populates="stock")
    factor_data = relationship("FactorData", back_populates="stock")


class DailyKline(Base):
    __tablename__ = "daily_kline"
    __table_args__ = (
        Index("idx_daily_kline_date", "trade_date"),
        Index("idx_daily_kline_code_date", "code", "trade_date"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), ForeignKey("stock_info.code"), nullable=False)
    trade_date = Column(Date, nullable=False)
    open = Column(Numeric(10, 2))
    high = Column(Numeric(10, 2))
    low = Column(Numeric(10, 2))
    close = Column(Numeric(10, 2))
    pre_close = Column(Numeric(10, 2))
    change = Column(Numeric(10, 2))
    pct_chg = Column(Numeric(8, 4))
    volume = Column(Numeric(18, 0))
    amount = Column(Numeric(18, 2))
    turnover_rate = Column(Numeric(8, 4))
    adj_factor = Column(Numeric(10, 6), default=1.0)

    stock = relationship("StockInfo", back_populates="daily_klines")


class FactorData(Base):
    __tablename__ = "factor_data"
    __table_args__ = (
        Index("idx_factor_date", "trade_date"),
        Index("idx_factor_code_date", "code", "trade_date"),
        Index("idx_factor_name", "factor_name"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), ForeignKey("stock_info.code"), nullable=False)
    trade_date = Column(Date, nullable=False)
    factor_name = Column(String(50), nullable=False)
    factor_value = Column(Numeric(18, 8))
    factor_rank = Column(Numeric(8, 4))

    stock = relationship("StockInfo", back_populates="factor_data")


class FinancialData(Base):
    __tablename__ = "financial_data"
    __table_args__ = (Index("idx_financial_code_period", "code", "report_period"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), ForeignKey("stock_info.code"), nullable=False)
    report_period = Column(Date, nullable=False)
    announce_date = Column(Date)

    revenue = Column(Numeric(18, 2))
    net_profit = Column(Numeric(18, 2))
    gross_profit = Column(Numeric(18, 2))
    operating_profit = Column(Numeric(18, 2))

    total_assets = Column(Numeric(18, 2))
    total_liab = Column(Numeric(18, 2))
    total_equity = Column(Numeric(18, 2))

    roe = Column(Numeric(8, 4))
    roa = Column(Numeric(8, 4))
    gross_margin = Column(Numeric(8, 4))
    net_margin = Column(Numeric(8, 4))
    asset_turnover = Column(Numeric(8, 4))
    debt_ratio = Column(Numeric(8, 4))

    pe_ttm = Column(Numeric(10, 2))
    pb = Column(Numeric(10, 2))
    ps_ttm = Column(Numeric(10, 2))

    revenue_yoy = Column(Numeric(8, 4))
    net_profit_yoy = Column(Numeric(8, 4))
    roe_yoy = Column(Numeric(8, 4))


class TradeCalendar(Base):
    __tablename__ = "trade_calendar"

    cal_date = Column(Date, primary_key=True)
    is_open = Column(Boolean, default=True)
    pretrade_date = Column(Date)
    exchange = Column(String(10), default="SSE")
