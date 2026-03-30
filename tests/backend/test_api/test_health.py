"""
Health Check API 测试用例
"""

import pytest
from fastapi.testclient import TestClient


class TestHealthAPI:
    """测试健康检查 API"""

    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        from backend.app.main import app

        return TestClient(app)

    def test_health_check(self, client):
        """测试健康检查端点"""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "timestamp" in data

    def test_liveness_probe(self, client):
        """测试存活探针"""
        response = client.get("/health/live")

        assert response.status_code == 200
        assert response.json()["status"] == "alive"

    def test_readiness_probe(self, client):
        """测试就绪探针"""
        response = client.get("/health/ready")

        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        # 可能返回 ready 或 not_ready，取决于系统状态


# 运行测试
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
