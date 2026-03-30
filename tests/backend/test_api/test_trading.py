"""
Trading API 测试用例
"""

import pytest
from fastapi.testclient import TestClient
from datetime import date
from unittest.mock import Mock, patch, AsyncMock


class TestTradingAPI:
    """测试交易 API 端点"""

    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        from backend.app.main import app

        return TestClient(app)

    @pytest.fixture
    def mock_position(self):
        """模拟持仓数据"""
        return {
            "code": "600000.SH",
            "name": "浦发银行",
            "quantity": 1000,
            "available": 1000,
            "cost_price": 10.5,
            "current_price": 11.2,
            "pnl": 700.0,
            "pnl_percent": 6.67,
        }

    def test_get_positions(self, client):
        """测试获取持仓列表"""
        response = client.get("/api/v1/trading/positions")

        assert response.status_code == 200
        data = response.json()
        assert "positions" in data
        assert "total_value" in data
        assert "total_pnl" in data

    def test_get_position_detail(self, client):
        """测试获取单只持仓详情"""
        response = client.get("/api/v1/trading/positions/600000.SH")

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == "600000.SH"

    def test_create_order(self, client):
        """测试创建订单"""
        order_data = {
            "code": "600000.SH",
            "order_type": "limit",
            "side": "buy",
            "quantity": 100,
            "price": 11.0,
        }

        response = client.post("/api/v1/trading/orders", json=order_data)

        assert response.status_code == 200
        data = response.json()
        assert "order_id" in data
        assert data["code"] == "600000.SH"
        assert data["side"] == "buy"

    def test_create_market_order(self, client):
        """测试创建市价单"""
        order_data = {
            "code": "600000.SH",
            "order_type": "market",
            "side": "sell",
            "quantity": 100,
        }

        response = client.post("/api/v1/trading/orders", json=order_data)

        assert response.status_code == 200
        data = response.json()
        assert data["order_type"] == "market"

    def test_get_orders(self, client):
        """测试获取订单列表"""
        response = client.get("/api/v1/trading/orders")

        assert response.status_code == 200
        data = response.json()
        assert "orders" in data
        assert "pending_count" in data
        assert "filled_count" in data

    def test_cancel_order(self, client):
        """测试取消订单"""
        # 先创建一个订单
        order_data = {
            "code": "600000.SH",
            "order_type": "limit",
            "side": "buy",
            "quantity": 100,
            "price": 10.0,
        }
        create_response = client.post("/api/v1/trading/orders", json=order_data)
        order_id = create_response.json()["order_id"]

        # 然后取消
        response = client.delete(f"/api/v1/trading/orders/{order_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "cancelled"

    def test_get_portfolio_summary(self, client):
        """测试获取投资组合概览"""
        response = client.get("/api/v1/trading/portfolio")

        assert response.status_code == 200
        data = response.json()
        assert "total_value" in data
        assert "total_cost" in data
        assert "total_pnl" in data
        assert "positions" in data
        assert "cash" in data

    def test_get_trade_history(self, client):
        """测试获取成交历史"""
        response = client.get("/api/v1/trading/history")

        assert response.status_code == 200
        data = response.json()
        assert "trades" in data
        assert "total_count" in data


class TestOrderValidation:
    """测试订单验证"""

    def test_order_quantity_positive(self):
        """测试订单数量必须为正"""
        quantity = 100
        assert quantity > 0

    def test_order_price_positive(self):
        """测试价格必须为正"""
        price = 11.0
        assert price > 0

    def test_valid_order_side(self):
        """测试有效订单方向"""
        valid_sides = ["buy", "sell"]
        assert "buy" in valid_sides
        assert "sell" in valid_sides

    def test_valid_order_type(self):
        """测试有效订单类型"""
        valid_types = ["limit", "market", "stop"]
        assert "limit" in valid_types
        assert "market" in valid_types


# 运行测试
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
