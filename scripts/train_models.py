#!/usr/bin/env python3
"""
ArcticQuant 模型训练脚本

用法:
    python scripts/train_models.py --model xgboost   # 训练 XGBoost
    python scripts/train_models.py --model lstm      # 训练 LSTM
    python scripts/train_models.py --model all       # 训练全部
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import asyncio
import logging
import argparse
from datetime import datetime, date, timedelta
from typing import Tuple, Optional
import pandas as pd
import numpy as np

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def prepare_xgboost_data(
    factors_path: str = "data/processed/factors.csv",
    klines_path: str = "data/raw/klines.csv",
    forward_days: int = 5,
    threshold: float = 0.03,
) -> Tuple[pd.DataFrame, pd.Series]:
    logger.info("准备 XGBoost 训练数据...")

    factors_df = pd.read_csv(factors_path)
    klines_df = pd.read_csv(klines_path)

    factors_df["trade_date"] = pd.to_datetime(factors_df["trade_date"])
    klines_df["trade_date"] = pd.to_datetime(klines_df["trade_date"])

    # 计算未来收益率作为标签
    klines_df = klines_df.sort_values(["code", "trade_date"])
    klines_df["future_return"] = (
        klines_df.groupby("code")["close"].pct_change(forward_days).shift(-forward_days)
    )

    # 合并因子和标签
    merged = factors_df.merge(
        klines_df[["code", "trade_date", "future_return"]], on=["code", "trade_date"], how="inner"
    )

    # 生成二分类标签: 涨幅超过阈值为正类
    merged["label"] = (merged["future_return"] > threshold).astype(int)

    # 选择因子列
    factor_cols = [
        c
        for c in merged.columns
        if c
        not in [
            "code",
            "trade_date",
            "future_return",
            "label",
            "open",
            "high",
            "low",
            "close",
            "volume",
            "amount",
        ]
    ]

    X = merged[factor_cols].fillna(0)
    y = merged["label"]

    logger.info(f"数据准备完成: {len(X)} 条样本, {len(factor_cols)} 个特征")
    logger.info(f"正类比例: {y.mean():.2%}")

    return X, y


def prepare_lstm_data(
    klines_path: str = "data/raw/klines.csv",
    seq_length: int = 60,
    forward_days: int = 5,
    up_threshold: float = 0.03,
    down_threshold: float = -0.03,
) -> Tuple[np.ndarray, np.ndarray]:
    logger.info("准备 LSTM 训练数据...")

    klines_df = pd.read_csv(klines_path)
    klines_df["trade_date"] = pd.to_datetime(klines_df["trade_date"])
    klines_df = klines_df.sort_values(["code", "trade_date"])

    # 计算未来收益率
    klines_df["future_return"] = (
        klines_df.groupby("code")["close"].pct_change(forward_days).shift(-forward_days)
    )

    # 3分类标签: 0=下跌, 1=震荡, 2=上涨
    def classify(r):
        if pd.isna(r):
            return np.nan
        if r >= up_threshold:
            return 2
        elif r <= down_threshold:
            return 0
        else:
            return 1

    klines_df["label"] = klines_df["future_return"].apply(classify)

    # 特征列
    feature_cols = ["open", "high", "low", "close", "volume"]

    X_list = []
    y_list = []

    for code in klines_df["code"].unique():
        stock_data = klines_df[klines_df["code"] == code].copy()
        stock_data = stock_data.dropna(subset=["label"])

        if len(stock_data) < seq_length + 1:
            continue

        # 归一化 (使用窗口内的最大最小值)
        for i in range(seq_length, len(stock_data)):
            window = stock_data.iloc[i - seq_length : i]

            features = window[feature_cols].values
            min_vals = features.min(axis=0)
            max_vals = features.max(axis=0)
            range_vals = max_vals - min_vals
            range_vals[range_vals == 0] = 1

            normalized = (features - min_vals) / range_vals

            X_list.append(normalized)
            y_list.append(int(stock_data.iloc[i]["label"]))

    X = np.array(X_list)
    y = np.array(y_list)

    logger.info(f"数据准备完成: {len(X)} 条序列, 形状: {X.shape}")
    logger.info(f"类别分布: 下跌={np.sum(y == 0)}, 震荡={np.sum(y == 1)}, 上涨={np.sum(y == 2)}")

    return X, y


def train_xgboost(
    X: pd.DataFrame, y: pd.Series, model_path: str = "data/models/xgboost_factor.pkl"
):
    from backend.ai.xgboost.model import XGBoostModel
    from sklearn.model_selection import train_test_split

    logger.info("开始训练 XGBoost 模型...")

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

    model = XGBoostModel(
        {
            "n_estimators": 300,
            "max_depth": 6,
            "learning_rate": 0.05,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "objective": "binary:logistic",
            "eval_metric": "auc",
            "random_state": 42,
            "early_stopping_rounds": 50,
        }
    )

    model.train(X_train, y_train, X_val, y_val)

    # 验证集评估
    y_pred = model.predict(X_val)
    from sklearn.metrics import roc_auc_score, accuracy_score

    auc = roc_auc_score(y_val, y_pred)
    acc = accuracy_score(y_val, (y_pred > 0.5).astype(int))

    logger.info(f"XGBoost 验证集 AUC: {auc:.4f}, 准确率: {acc:.4f}")

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    model.save(model_path)

    return model


def train_lstm(
    X: np.ndarray,
    y: np.ndarray,
    model_path: str = "data/models/lstm_trend.pt",
    epochs: int = 50,
    batch_size: int = 64,
):
    from backend.ai.lstm.model import LSTMModelWrapper
    from sklearn.model_selection import train_test_split

    logger.info("开始训练 LSTM 模型...")

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

    input_size = X.shape[2]
    model = LSTMModelWrapper(
        input_size=input_size,
        config={
            "hidden_size": 128,
            "num_layers": 2,
            "dropout": 0.3,
            "num_classes": 3,
            "learning_rate": 0.001,
            "device": "cpu",  # 或 "cuda"
        },
    )

    n_batches = len(X_train) // batch_size

    for epoch in range(epochs):
        total_loss = 0

        indices = np.random.permutation(len(X_train))
        X_train_shuffled = X_train[indices]
        y_train_shuffled = y_train[indices]

        for i in range(n_batches):
            start = i * batch_size
            end = start + batch_size

            X_batch = X_train_shuffled[start:end]
            y_batch = y_train_shuffled[start:end]

            loss = model.train_step(X_batch, y_batch)
            total_loss += loss

        if (epoch + 1) % 10 == 0:
            preds, probs = model.predict(X_val)
            accuracy = np.mean(preds == y_val)
            logger.info(
                f"Epoch {epoch + 1}/{epochs}, Loss: {total_loss / n_batches:.4f}, Val Acc: {accuracy:.4f}"
            )

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    model.save(model_path)

    return model


async def main():
    parser = argparse.ArgumentParser(description="ArcticQuant 模型训练")
    parser.add_argument(
        "--model", choices=["xgboost", "lstm", "all"], default="all", help="要训练的模型类型"
    )
    parser.add_argument("--epochs", type=int, default=50, help="LSTM 训练轮数")
    args = parser.parse_args()

    os.makedirs("data/models", exist_ok=True)

    try:
        if args.model in ["xgboost", "all"]:
            logger.info("=== XGBoost 训练 ===")
            X, y = prepare_xgboost_data()
            train_xgboost(X, y)

        if args.model in ["lstm", "all"]:
            logger.info("=== LSTM 训练 ===")
            X, y = prepare_lstm_data()
            train_lstm(X, y, epochs=args.epochs)

        logger.info("=== 模型训练完成 ===")

    except FileNotFoundError as e:
        logger.error(f"数据文件不存在: {e}")
        logger.info("请先运行 python scripts/fetch_data.py --mode full 获取数据")
    except Exception as e:
        logger.error(f"训练失败: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
