"""
测试风险管理器
"""

import pytest
from datetime import datetime

from backend.trading.risk.manager import RiskManager, RiskConfig, RiskCheckResult
from backend.trading.engine.base import Position, OrderDirection


def test_risk_manager_basic():
    """测试风险管理器基本功能"""
    config = RiskConfig(
        max_position_ratio=0.8, single_stock_max=0.1, stop_loss=0.08, take_profit=0.15
    )
    manager = RiskManager(config)

    assert manager.config.max_position_ratio == 0.8
    assert manager.config.single_stock_max == 0.1


def test_check_order_position_limit():
    """测试仓位限制检查"""
    config = RiskConfig(max_position_ratio=0.8, single_stock_max=0.1)
    manager = RiskManager(config)

    # 设置初始资产
    manager.daily_stats["start_asset"] = 1000000

    # 创建订单：买入 100 万的股票
    from backend.trading.engine.base import Order, OrderType

    order = Order(
        order_id="test_001",
        code="600000.SH",
        direction=OrderDirection.BUY,
        price=10.0,
        volume=100000,
        order_type=OrderType.LIMIT,
    )

    positions = {}
    total_asset = 1000000
    current_prices = {"600000.SH": 10.0}

    result = manager.check_order(order, positions, total_asset, current_prices)

    # 100万买入占总仓位100%，超过80%限制
    assert result.allowed == False
    assert "总仓位" in result.reason


def test_check_order_sufficient_funds():
    """测试资金充足检查"""
    config = RiskConfig()
    manager = RiskManager(config)

    order = Order(
        order_id="test_002",
        code="600000.SH",
        direction=OrderDirection.BUY,
        price=10.0,
        volume=50000,
        order_type=OrderType.LIMIT,
    )

    positions = {}  # 无持仓
    total_asset = 1000000
    current_prices = {"600000.SH": 10.0}

    result = manager.check_order(order, positions, total_asset, current_prices)

    # 50万买入应该被允许
    assert result.allowed == True


def test_check_position_stop_loss():
    """测试止损检查"""
    config = RiskConfig(stop_loss=0.08)
    manager = RiskManager(config)

    position = Position(
        code="600000.SH",
        volume=1000,
        cost_price=10.0,
        market_value=9000,
        profit_loss=-1000,
        profit_pct=-10.0,
    )

    current_price = 9.0  # 亏损10%，触发止损

    result = manager.check_position_risk("600000.SH", position, current_price, 100000)

    assert result["action"] == "SELL"
    assert result["reason"] == "触发止损"


def test_check_position_take_profit():
    """测试止盈检查"""
    config = RiskConfig(take_profit=0.15)
    manager = RiskManager(config)

    position = Position(
        code="600000.SH",
        volume=1000,
        cost_price=10.0,
        market_value=11500,
        profit_loss=1500,
        profit_pct=15.0,
    )

    current_price = 11.5  # 盈利15%，触发止盈

    result = manager.check_position_risk("600000.SH", position, current_price, 100000)

    assert result["action"] == "SELL"
    assert result["reason"] == "触发止盈"


def test_check_daily_loss_limit():
    """测试日亏损限制"""
    config = RiskConfig(daily_loss_limit=0.03)
    manager = RiskManager(config)

    manager.daily_stats["start_asset"] = 1000000

    # 当日亏损 5%
    current_asset = 950000

    result = manager.check_daily_loss(current_asset)

    assert result["action"] == "STOP_TRADING"
    assert result["reason"] == "触发日亏损限制"


def test_risk_summary():
    """测试风险摘要"""
    config = RiskConfig(
        max_position_ratio=0.8,
        single_stock_max=0.1,
        take_profit=0.15,
        stop_loss=0.08,
        daily_loss_limit=0.03,
    )
    manager = RiskManager(config)

    manager.daily_stats["trades_count"] = 5
    manager.daily_stats["realized_pnl"] = -1000.0

    summary = manager.get_risk_summary()

    assert summary["daily_trades"] == 5
    assert summary["daily_pnl"] == -1000.0
    assert summary["max_position_ratio"] == 0.8
    assert summary["take_profit"] == 0.15


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
