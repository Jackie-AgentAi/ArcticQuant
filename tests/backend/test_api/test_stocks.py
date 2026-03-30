"""
Stocks API 测试用例
"""

import pytest
from fastapi.testclient import TestClient
from datetime import date
from unittest.mock import Mock, patch


class TestStocksAPI:
    """测试股票 API 端点"""

    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        from backend.app.main import app

        return TestClient(app)

    @pytest.fixture
    def mock_stock_data(self):
        """模拟股票数据"""
        return {
            "code": "600000.SH",
            "name": "浦发银行",
            "market": "sh",
            "list_date": "1999-11-10",
        }

    def test_get_stock_list(self, client):
        """测试获取股票列表"""
        response = client.get("/api/v1/stocks/", params={"limit": 10, "offset": 0})

        assert response.status_code == 200
        data = response.json()
        assert "stocks" in data
        assert "total" in data
        assert len(data["stocks"]) <= 10

    def test_get_stock_detail(self, client):
        """测试获取单只股票详情"""
        response = client.get("/api/v1/stocks/600000.SH")

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == "600000.SH"

    def test_get_stock_quote(self, client):
        """测试获取股票报价"""
        response = client.get("/api/v1/stocks/600000.SH/quote")

        assert response.status_code == 200
        data = response.json()
        assert "price" in data
        assert "change" in data
        assert "change_percent" in data

    def test_get_stock_kline(self, client):
        """测试获取股票K线数据"""
        response = client.get(
            "/api/v1/stocks/600000.SH/kline",
            params={
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "freq": "daily",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert len(data["data"]) > 0

    def test_get_stock_factors(self, client):
        """测试获取股票因子数据"""
        response = client.get("/api/v1/stocks/600000.SH/factors")

        assert response.status_code == 200
        data = response.json()
        assert "factors" in data
        assert len(data["factors"]) > 0

    def test_search_stocks(self, client):
        """测试搜索股票"""
        response = client.get("/api/v1/stocks/search", params={"q": "浦发"})

        assert response.status_code == 200
        data = response.json()
        assert "results" in data

    def test_get_market_summary(self, client):
        """测试获取市场概览"""
        response = client.get("/api/v1/stocks/market/summary")

        assert response.status_code == 200
        data = response.json()
        assert "indices" in data
        assert "total_market_cap" in data
        assert "up_count" in data
        assert "down_count" in data

    def test_get_stock_not_found(self, client):
        """测试股票不存在的情况"""
        response = client.get("/api/v1/stocks/999999.SH")

        # 期望返回 404
        assert response.status_code == 404


class TestStockValidation:
    """测试股票代码验证"""

    def test_valid_sh_stock(self):
        """测试有效上海股票代码"""
        import re

        pattern = r"^[0-9]{6}\.SH$"
        assert re.match(pattern, "600000.SH")
        assert re.match(pattern, "000001.SH")

    def test_valid_sz_stock(self):
        """测试有效深圳股票代码"""
        import re

        pattern = r"^[0-9]{6}\.SZ$"
        assert re.match(pattern, "000001.SZ")
        assert re.match(pattern, "300750.SZ")

    def test_invalid_stock_code(self):
        """测试无效股票代码"""
        import re

        pattern = r"^[0-9]{6}\.(SH|SZ)$"
        assert not re.match(pattern, "600000.XH")
        assert not re.match(pattern, "60000.SH")
        assert not re.match(pattern, "SH600000")


# 运行测试
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
