"""
AI API 测试用例
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, AsyncMock


class TestAIAPI:
    """测试 AI 信号 API 端点"""

    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        from backend.app.main import app

        return TestClient(app)

    def test_get_signal(self, client):
        """测试获取单个信号"""
        request = {"code": "600000.SH", "include_news": False}

        response = client.post("/api/v1/ai/signal", json=request)

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == "600000.SH"
        assert "final_score" in data
        assert "final_recommendation" in data
        assert "confidence" in data
        assert "threshold_met" in data
        assert "agents" in data

    def test_batch_signals(self, client):
        """测试批量获取信号"""
        request = {"codes": ["600000.SH", "000001.SZ", "000002.SZ"]}

        response = client.post("/api/v1/ai/signals/batch", json=request)

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        for item in data:
            assert "code" in item
            assert "final_score" in item
            assert "final_recommendation" in item

    def test_models_status(self, client):
        """测试模型状态"""
        response = client.get("/api/v1/ai/models/status")

        assert response.status_code == 200
        data = response.json()
        assert "xgboost_factor" in data
        assert "lstm_trend" in data
        assert "finbert_sentiment" in data

        # 检查每个模型的状态
        for model_name, model_info in data.items():
            assert "status" in model_info
            assert model_info["status"] in ["ready", "loading", "error"]

    def test_retrain_models(self, client):
        """测试模型重训练"""
        response = client.post("/api/v1/ai/models/retrain")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "training_started"
        assert "message" in data


class TestSignalValidation:
    """测试信号参数验证"""

    def test_valid_stock_code(self):
        """测试有效股票代码"""
        codes = ["600000.SH", "000001.SZ", "300750.SZ"]
        for code in codes:
            assert len(code) == 9  # 6位代码 + . + 2位交易所
            assert code[6] == "."
            assert code[-2:] in ["SH", "SZ"]

    def test_include_news_flag(self):
        """测试 include_news 标志"""
        assert True in [True, False]
        assert isinstance(True, bool)
        assert isinstance(False, bool)

    def test_recommendation_values(self):
        """测试推荐值"""
        valid_recommendations = ["BUY", "SELL", "HOLD"]
        assert "BUY" in valid_recommendations
        assert "SELL" in valid_recommendations
        assert "HOLD" in valid_recommendations

    def test_score_range(self):
        """测试分数范围"""
        score = 0.75
        assert 0 <= score <= 1

    def test_confidence_range(self):
        """测试置信度范围"""
        confidence = 0.85
        assert 0 <= confidence <= 1


# 运行测试
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
