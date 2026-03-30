"""
XGBoost 多因子选股模型实现
"""

import xgboost as xgb
import pandas as pd
import numpy as np
import os
import joblib
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class XGBoostModel:
    """
    XGBoost 选股模型包装类
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {
            "n_estimators": 500,
            "max_depth": 6,
            "learning_rate": 0.05,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "objective": "binary:logistic",
            "eval_metric": "auc",
            "random_state": 42,
        }
        self.model = None
        self.features = []

    def train(
        self, X: pd.DataFrame, y: pd.Series, X_val: pd.DataFrame = None, y_val: pd.Series = None
    ):
        """
        训练模型
        """
        self.features = X.columns.tolist()

        self.model = xgb.XGBClassifier(**self.config)

        eval_set = []
        if X_val is not None and y_val is not None:
            eval_set.append((X_val, y_val))

        self.model.fit(X, y, eval_set=eval_set if eval_set else None, verbose=False)
        logger.info("XGBoost 模型训练完成")

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        预测概率
        """
        if self.model is None:
            raise ValueError("模型尚未训练或加载")

        # 确保特征顺序一致
        X = X[self.features]
        return self.model.predict_proba(X)[:, 1]

    def save(self, path: str):
        """保存模型"""
        if not os.path.exists(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))

        data = {"model": self.model, "features": self.features, "config": self.config}
        joblib.dump(data, path)
        logger.info(f"模型保存至: {path}")

    def load(self, path: str):
        """加载模型"""
        if not os.path.exists(path):
            raise FileNotFoundError(f"找不到模型文件: {path}")

        data = joblib.load(path)
        self.model = data["model"]
        self.features = data["features"]
        self.config = data["config"]
        logger.info(f"模型从 {path} 加载完成")
