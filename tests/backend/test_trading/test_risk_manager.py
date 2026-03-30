import pytest
from unittest.mock import MagicMock
from datetime import datetime


class TestRiskManager:
    @pytest.fixture
    def risk_manager(self):
        from backend.trading.risk.manager import RiskManager, RiskConfig

        return RiskManager(RiskConfig())

    @pytest.fixture
    def sample_order(self):
        from backend.trading.engine.base import Order, OrderDirection

        return Order(
            order_id="test_001",
            code="600000.SH",
            direction=OrderDirection.BUY,
            price=10.0,
            volume=1000,
        )

    @pytest.fixture
    def sample_positions(self):
        from backend.trading.engine.base import Position

        return {
            "600001.SH": Position(
                code="600001.SH",
                volume=500,
                cost_price=15.0,
                market_value=8000.0,
            )
        }

    def test_check_order_within_limits(self, risk_manager, sample_order, sample_positions):
        result = risk_manager.check_order(
            order=sample_order,
            positions=sample_positions,
            total_asset=100000.0,
            current_prices={"600000.SH": 10.0},
        )

        assert result.allowed is True

    def test_check_order_exceeds_single_stock_limit(self, risk_manager, sample_positions):
        from backend.trading.engine.base import Order, OrderDirection

        large_order = Order(
            order_id="test_002",
            code="600000.SH",
            direction=OrderDirection.BUY,
            price=10.0,
            volume=15000,
        )

        result = risk_manager.check_order(
            order=large_order,
            positions=sample_positions,
            total_asset=100000.0,
            current_prices={"600000.SH": 10.0},
        )

        assert result.allowed is False or result.adjusted_volume is not None

    def test_check_order_max_value_exceeded(self, risk_manager, sample_positions):
        from backend.trading.engine.base import Order, OrderDirection

        huge_order = Order(
            order_id="test_003",
            code="600000.SH",
            direction=OrderDirection.BUY,
            price=100.0,
            volume=10000,
        )

        result = risk_manager.check_order(
            order=huge_order,
            positions=sample_positions,
            total_asset=1000000.0,
            current_prices={"600000.SH": 100.0},
        )

        assert result.allowed is False
        assert "超过限制" in result.reason

    def test_check_position_risk_take_profit(self, risk_manager):
        from backend.trading.engine.base import Position

        position = Position(
            code="600000.SH",
            volume=1000,
            cost_price=10.0,
            market_value=12000.0,
        )

        result = risk_manager.check_position_risk(
            code="600000.SH",
            position=position,
            current_price=11.6,  # 16% profit
            total_asset=100000.0,
        )

        assert result["action"] == "SELL"
        assert "止盈" in result["reason"]

    def test_check_position_risk_stop_loss(self, risk_manager):
        from backend.trading.engine.base import Position

        position = Position(
            code="600000.SH",
            volume=1000,
            cost_price=10.0,
            market_value=9000.0,
        )

        result = risk_manager.check_position_risk(
            code="600000.SH",
            position=position,
            current_price=9.0,  # 10% loss
            total_asset=100000.0,
        )

        assert result["action"] == "SELL"
        assert "止损" in result["reason"]

    def test_daily_loss_limit(self, risk_manager):
        risk_manager.reset_daily_stats(100000.0)

        result = risk_manager.check_daily_loss(96000.0)

        assert result["action"] == "STOP_TRADING"
        assert "日亏损限制" in result["reason"]

    def test_record_trade(self, risk_manager):
        risk_manager.reset_daily_stats(100000.0)

        risk_manager.record_trade("BUY", 1000)
        risk_manager.record_trade("SELL", 1000, pnl=500.0)

        assert risk_manager.daily_stats["trades_count"] == 2
        assert risk_manager.daily_stats["realized_pnl"] == 500.0

    def test_max_trades_per_day(self, risk_manager, sample_order, sample_positions):
        risk_manager.reset_daily_stats(100000.0)

        for _ in range(20):
            risk_manager.record_trade("BUY", 100)

        result = risk_manager.check_order(
            order=sample_order,
            positions=sample_positions,
            total_asset=100000.0,
            current_prices={"600000.SH": 10.0},
        )

        assert result.allowed is False
        assert "交易次数" in result.reason
