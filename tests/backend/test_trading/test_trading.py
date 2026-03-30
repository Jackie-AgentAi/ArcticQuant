"""
交易系统测试用例
"""

import pytest
from datetime import datetime, date
from unittest.mock import Mock, AsyncMock

from backend.trading.engine.base import Order, OrderDirection, OrderStatus, OrderType, Position
from backend.trading.engine.paper import PaperTradingEngine
from backend.trading.order.manager import OrderManager
from backend.trading.risk.manager import RiskManager, RiskConfig
from backend.backtest.engine import BacktestEngine


class TestOrderDataClass:
    """测试订单数据类"""

    def test_order_creation(self):
        """测试订单创建"""
        order = Order(
            order_id="test_001",
            code="600000.SH",
            direction=OrderDirection.BUY,
            price=10.5,
            volume=1000,
        )

        assert order.order_id == "test_001"
        assert order.code == "600000.SH"
        assert order.direction == OrderDirection.BUY
        assert order.price == 10.5
        assert order.volume == 1000
        assert order.status == OrderStatus.PENDING

    def test_order_status_transitions(self):
        """测试订单状态转换"""
        order = Order(
            order_id="test_002",
            code="000001.SZ",
            direction=OrderDirection.SELL,
            price=15.0,
            volume=500,
        )

        assert order.status == OrderStatus.PENDING

        order.status = OrderStatus.FILLED
        assert order.status == OrderStatus.FILLED
        assert order.filled_price > 0

    def test_position_creation(self):
        """测试持仓创建"""
        position = Position(code="600000.SH", volume=1000, cost_price=10.0)

        assert position.code == "600000.SH"
        assert position.volume == 1000
        assert position.cost_price == 10.0
        assert position.market_value == 0.0
        assert position.profit_loss == 0.0


class TestPaperTradingEngine:
    """测试模拟交易引擎"""

    @pytest.fixture
    def engine(self):
        """创建引擎实例"""
        return PaperTradingEngine(
            {
                "initial_capital": 1000000,
                "max_position_ratio": 0.8,
                "single_stock_max": 0.1,
            }
        )

    @pytest.mark.asyncio
    async def test_engine_initialize(self, engine):
        """测试引擎初始化"""
        result = await engine.initialize()
        assert result == True
        assert engine.cash == 1000000
        assert engine.is_initialized == True

    @pytest.mark.asyncio
    async def test_submit_buy_order(self, engine):
        """测试提交买入订单"""
        result = await engine.submit_order(
            code="600000.SH", direction="BUY", price=10.0, volume=1000
        )

        assert result["status"] == "pending"
        assert result["code"] == "600000.SH"
        assert len(engine.orders) == 1

        # 验证订单已创建
        order = engine.orders[0]
        assert order.direction == OrderDirection.BUY
        assert order.status == OrderStatus.PENDING

    @pytest.mark.asyncio
    async def test_submit_sell_order(self, engine):
        """测试提交卖出订单"""
        # 先添加持仓
        engine.positions["000001.SZ"] = Position(
            code="000001.SZ",
            volume=1000,
            cost_price=15.0,
            market_value=15000,
            profit_loss=0,
            profit_pct=0,
        )

        result = await engine.submit_order(
            code="000001.SZ", direction="SELL", price=16.0, volume=500
        )

        assert result["status"] == "pending"
        assert len(engine.orders) == 1

    @pytest.mark.asyncio
    async def test_cancel_order(self, engine):
        """测试取消订单"""
        # 创建订单
        await engine.submit_order(code="600000.SH", direction="BUY", price=10.0, volume=1000)

        order_id = engine.orders[0].order_id
        result = await engine.cancel_order(order_id)

        assert result["status"] == "cancelled"
        assert engine.orders[0].status == OrderStatus.CANCELLED

    @pytest.mark.asyncio
    async def test_insufficient_funds(self, engine):
        """测试资金不足"""
        result = await engine.submit_order(
            code="600000.SH",
            direction="BUY",
            price=100.0,
            volume=100000,  # 需要 1000万
        )

        assert result["status"] == "rejected"
        assert "资金不足" in result["reason"]

    @pytest.mark.asyncio
    async def test_get_account(self, engine):
        """测试获取账户信息"""
        account = await engine.get_account()

        assert account["total_asset"] == 1000000.0
        assert account["available_cash"] == 1000000.0
        assert account["market_value"] == 0.0
        assert account["positions_count"] == 0

    @pytest.mark.asyncio
    async def test_get_positions(self, engine):
        """测试获取持仓"""
        # 添加持仓
        engine.positions["600000.SH"] = Position(
            code="600000.SH",
            volume=1000,
            cost_price=10.0,
            market_value=11000,
            profit_loss=1000,
            profit_pct=10.0,
        )

        positions = await engine.get_positions()

        assert len(positions) == 1
        assert positions[0]["code"] == "600000.SH"
        assert positions[0]["volume"] == 1000


class TestOrderManager:
    """测试订单管理器"""

    @pytest.fixture
    def manager(self):
        """创建管理器实例"""
        return OrderManager()

    def test_create_order(self, manager):
        """测试创建订单"""
        order = manager.create_order(code="600000.SH", direction="BUY", price=10.0, volume=1000)

        assert order.order_id is not None
        assert order.code == "600000.SH"
        assert order.status == OrderStatus.PENDING
        assert len(manager.orders) == 1

    def test_cancel_order(self, manager):
        """测试取消订单"""
        order = manager.create_order(code="000001.SZ", direction="SELL", price=15.0, volume=500)

        result = manager.cancel_order(order.order_id)

        assert result == True
        assert order.status == OrderStatus.CANCELLED

    def test_fill_order(self, manager):
        """测试订单成交"""
        order = manager.create_order(code="600000.SH", direction="BUY", price=10.0, volume=1000)

        manager.fill_order(
            order_id=order.order_id, filled_price=10.2, filled_volume=1000, commission=30.0
        )

        assert order.status == OrderStatus.FILLED
        assert order.filled_price == 10.2
        assert order.commission == 30.0

    def test_get_orders_by_status(self, manager):
        """测试按状态查询订单"""
        # 创建多个订单
        manager.create_order("600000.SH", "BUY", 10.0, 1000)
        manager.create_order("000001.SZ", "SELL", 15.0, 500)

        # 取消一个
        orders = list(manager.orders.values())
        manager.cancel_order(orders[0].order_id)

        pending = manager.get_orders_by_status(OrderStatus.PENDING)
        cancelled = manager.get_orders_by_status(OrderStatus.CANCELLED)

        assert len(pending) == 1
        assert len(cancelled) == 1

    def test_order_statistics(self, manager):
        """测试订单统计"""
        for i in range(5):
            manager.create_order(f"60000{i}.SH", "BUY", 10.0, 1000)

        orders = list(manager.orders.values())
        orders[0].status = OrderStatus.FILLED
        orders[1].status = OrderStatus.CANCELLED

        stats = manager.get_order_statistics()

        assert stats["total_orders"] == 5
        assert stats["filled_orders"] == 1
        assert stats["cancelled_orders"] == 1
        assert stats["pending_orders"] == 3


class TestRiskManager:
    """测试风险管理器"""

    @pytest.fixture
    def manager(self):
        """创建风险管理器实例"""
        config = RiskConfig(
            max_position_ratio=0.8, single_stock_max=0.1, stop_loss=0.08, daily_loss_limit=0.03
        )
        return RiskManager(config)

    def test_check_order_position_limit(self, manager):
        """测试仓位限制检查"""
        order = Order(
            order_id="test_001",
            code="600000.SH",
            direction=OrderDirection.BUY,
            price=10.0,
            volume=100000,  # 大额订单
        )

        positions = {}
        total_asset = 1000000
        current_prices = {"600000.SH": 10.0}

        result = manager.check_order(order, positions, total_asset, current_prices)

        assert result.allowed == False
        assert "总仓位" in result.reason

    def test_check_order_sufficient_funds(self, manager):
        """测试资金充足检查"""
        order = Order(
            order_id="test_002",
            code="600000.SH",
            direction=OrderDirection.BUY,
            price=10.0,
            volume=50000,
        )

        positions = {}
        total_asset = 1000000
        current_prices = {"600000.SH": 10.0}

        result = manager.check_order(order, positions, total_asset, current_prices)

        assert result.allowed == True

    def test_check_position_stop_loss(self, manager):
        """测试止损检查"""
        position = Position(
            code="600000.SH",
            volume=1000,
            cost_price=10.0,
            market_value=9000,
            profit_loss=-1000,
            profit_pct=-10.0,
        )

        result = manager.check_position_risk("600000.SH", position, 9.0, 100000)

        assert result["action"] == "SELL"
        assert result["reason"] == "触发止损"

    def test_check_position_take_profit(self, manager):
        """测试止盈检查"""
        position = Position(
            code="600000.SH",
            volume=1000,
            cost_price=10.0,
            market_value=11500,
            profit_loss=1500,
            profit_pct=15.0,
        )

        result = manager.check_position_risk("600000.SH", position, 11.5, 100000)

        assert result["action"] == "SELL"
        assert result["reason"] == "触发止盈"

    def test_check_daily_loss_limit(self, manager):
        """测试日亏损限制"""
        manager.daily_stats["start_asset"] = 1000000

        result = manager.check_daily_loss(950000)

        assert result["action"] == "STOP_TRADING"
        assert result["reason"] == "触发日亏损限制"

    def test_risk_summary(self, manager):
        """测试风险摘要"""
        manager.daily_stats["trades_count"] = 5
        manager.daily_stats["realized_pnl"] = -1000.0

        summary = manager.get_risk_summary()

        assert summary["daily_trades"] == 5
        assert summary["daily_pnl"] == -1000.0
        assert summary["max_position_ratio"] == 0.8
        assert summary["stop_loss"] == 0.08


class TestBacktestEngine:
    """测试回测引擎"""

    @pytest.fixture
    def engine(self):
        """创建回测引擎"""
        return BacktestEngine(
            {
                "initial_capital": 1000000,
                "commission_rate": 0.0003,
                "stamp_duty": 0.001,
                "slippage": 0.001,
            }
        )

    def test_engine_initialization(self, engine):
        """测试引擎初始化"""
        assert engine.capital == 1000000
        assert len(engine.positions) == 0
        assert len(engine.orders) == 0
        assert len(engine.trades) == 0

    def test_get_results_empty(self, engine):
        """测试空结果"""
        results = engine.get_results()

        assert results == {}

    def test_run_backtest(self, engine):
        """测试运行回测"""
        # 创建测试数据
        dates = pd.date_range(start="2024-01-01", end="2024-01-31", freq="B")
        data = []
        for d in dates:
            for code in ["600000.SH", "000001.SZ"]:
                data.append(
                    {
                        "trade_date": d.date(),
                        "code": code,
                        "open": 10.0,
                        "high": 10.5,
                        "low": 9.5,
                        "close": 10.0 + (hash(code) % 100) / 1000,
                        "volume": 1000000,
                        "amount": 10000000,
                    }
                )

        df = pd.DataFrame(data)

        class MockStrategy:
            def get_signals(self, day_data):
                signals = {}
                for _, row in day_data.iterrows():
                    signals[row["code"]] = {"recommendation": "BUY"}
                return signals

        results = engine.run_backtest(df, MockStrategy())

        assert "total_return" in results
        assert "annual_return" in results
        assert "sharpe_ratio" in results
        assert "max_drawdown" in results
        assert "final_nav" in results
        assert "total_trades" in results
        assert "daily_records" in results


# 运行测试
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
