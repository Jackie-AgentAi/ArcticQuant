import pytest
import numpy as np
import pandas as pd
from unittest.mock import patch, MagicMock
import tempfile
import os


class TestXGBoostModel:
    @pytest.fixture
    def model(self):
        from backend.ai.xgboost.model import XGBoostModel

        return XGBoostModel()

    @pytest.fixture
    def sample_training_data(self):
        np.random.seed(42)
        n_samples = 1000
        n_features = 10

        X = pd.DataFrame(
            np.random.randn(n_samples, n_features),
            columns=[f"feature_{i}" for i in range(n_features)],
        )
        y = pd.Series((np.random.randn(n_samples) > 0).astype(int))

        return X, y

    def test_model_initialization(self, model):
        assert model.config is not None
        assert model.model is None
        assert model.features == []

    def test_model_training(self, model, sample_training_data):
        X, y = sample_training_data

        X_train, X_val = X[:800], X[800:]
        y_train, y_val = y[:800], y[800:]

        model.train(X_train, y_train, X_val, y_val)

        assert model.model is not None
        assert len(model.features) == 10

    def test_model_prediction(self, model, sample_training_data):
        X, y = sample_training_data
        model.train(X[:800], y[:800])

        predictions = model.predict(X[800:])

        assert len(predictions) == 200
        assert all(0 <= p <= 1 for p in predictions)

    def test_model_save_load(self, model, sample_training_data):
        X, y = sample_training_data
        model.train(X[:800], y[:800])

        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = os.path.join(tmpdir, "test_model.pkl")
            model.save(model_path)

            assert os.path.exists(model_path)

            new_model = type(model)()
            new_model.load(model_path)

            assert new_model.model is not None
            assert new_model.features == model.features

    def test_prediction_without_training(self, model, sample_training_data):
        X, _ = sample_training_data

        with pytest.raises(ValueError, match="模型尚未训练或加载"):
            model.predict(X[:10])


class TestFactorAgent:
    @pytest.fixture
    def agent(self):
        from backend.ai.agents.factor_agent import FactorAgent

        return FactorAgent()

    def test_agent_initialization(self, agent):
        assert agent.agent_id is not None
        assert agent.weight > 0

    @pytest.mark.asyncio
    async def test_agent_analyze_with_mock(self, agent, sample_factor_data):
        with patch.object(agent, "model") as mock_model:
            mock_model.predict.return_value = np.array([0.75])

            result = await agent.analyze("600000.SH", sample_factor_data)

            assert result is not None
            assert hasattr(result, "score")
            assert hasattr(result, "recommendation")
