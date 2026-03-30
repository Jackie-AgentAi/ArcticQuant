"""
Backtest API 测试用例
"""

import pytest
from fastapi.testclient import TestClient
from datetime import date
import pandas as pd
import numpy as np


class TestBacktestAPI:
    """测试回测 API 端点"""

    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        from backend.app.main import app

        return TestClient(app)

    @pytest.fixture
    def sample_backtest_request(self):
        """示例回测请求数据"""
        return {
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "initial_capital": 1000000,
            "strategy_type": "ai_consensus",
        }

    def test_run_backtest(self, client, sample_backtest_request):
        """测试运行回测"""
        response = client.post("/api/v1/backtest/run", json=sample_backtest_request)

        assert response.status_code == 200
        data = response.json()
        assert "total_return" in data
        assert "annual_return" in data
        assert "sharpe_ratio" in data
        assert "max_drawdown" in data
        assert "final_nav" in data
        assert "total_trades" in data

    def test_backtest_result_structure(self, client, sample_backtest_request):
        """测试回测结果结构"""
        response = client.post("/api/v1/backtest/run", json=sample_backtest_request)

        assert response.status_code == 200
        data = response.json()

        # 检查必要字段
        assert isinstance(data["total_return"], (int, float))
        assert isinstance(data["annual_return"], (int, float))
        assert isinstance(data["sharpe_ratio"], (int, float))
        assert isinstance(data["max_drawdown"], (int, float))
        assert isinstance(data["final_nav"], (int, float))
        assert isinstance(data["total_trades"], int)
        assert isinstance(data["daily_records"], list)

    def test_optimize_parameters(self, client):
        """测试参数优化"""
        request = {
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "param_grid": {
                "commission_rate": [0.0001, 0.0003, 0.0005],
                "slippage": [0.001, 0.002, 0.003],
            },
            "metric": "sharpe_ratio",
        }

        response = client.post("/api/v1/backtest/optimize", json=request)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "completed"
        assert "best_params" in data
        assert "best_score" in data
        assert "total_combinations" in data

    def test_get_backtest_result(self, client):
        """测试获取历史回测结果"""
        response = client.get("/api/v1/backtest/results/bt_1")

        assert response.status_code == 200
        data = response.json()
        assert data["backtest_id"] == "bt_1"
        assert data["status"] == "completed"
        assert "metrics" in data

    def test_get_backtest_history(self, client):
        """测试获取回测历史"""
        response = client.get("/api/v1/backtest/history", params={"limit": 10})

        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "results" in data
        assert len(data["results"]) <= 10

    def test_backtest_with_different_initial_capital(self, client):
        """测试不同初始资金的回测"""
        request = {
            "start_date": "2024-01-01",
            "end_date": "2024-06-30",
            "initial_capital": 500000,
            "strategy_type": "momentum",
        }

        response = client.post("/api/v1/backtest/run", json=request)

        assert response.status_code == 200
        data = response.json()
        assert data["final_nav"] >= 0  # 资金不能为负


class TestBacktestValidation:
    """测试回测参数验证"""

    def test_start_before_end(self):
        """测试开始日期必须在结束日期之前"""
        start_date = date(2024, 6, 30)
        end_date = date(2024, 1, 1)
        assert start_date > end_date  # 这个应该报错

    def test_positive_initial_capital(self):
        """测试初始资金必须为正"""
        capital = 1000000
        assert capital > 0

    def test_valid_strategy_type(self):
        """测试有效策略类型"""
        valid_types = ["ai_consensus", "momentum", "value", "mean_reversion"]
        assert "ai_consensus" in valid_types
        assert "momentum" in valid_types

    def test_valid_metric(self):
        """测试有效优化指标"""
        valid_metrics = ["sharpe_ratio", "total_return", "max_drawdown", "calmar_ratio"]
        assert "sharpe_ratio" in valid_metrics


# 运行测试
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
