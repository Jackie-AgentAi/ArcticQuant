"""
LSTM 价格趋势分类模型实现 (PyTorch)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import os
from typing import Dict, Any, Optional


class StockLSTM(nn.Module):
    """
    LSTM 模型架构: 双层 LSTM + Attention + 全连接
    """

    def __init__(
        self,
        input_size: int,
        hidden_size: int = 128,
        num_layers: int = 2,
        dropout: float = 0.3,
        num_classes: int = 3,
    ):
        super(StockLSTM, self).__init__()

        self.hidden_size = hidden_size
        self.num_layers = num_layers

        # LSTM 层
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0,
        )

        # Attention 机制 (简单版本)
        self.attention_weights = nn.Parameter(torch.randn(hidden_size, 1))

        # 全连接层
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, 64), nn.ReLU(), nn.Dropout(dropout), nn.Linear(64, num_classes)
        )

    def forward(self, x):
        # x shape: (batch_size, seq_len, input_size)

        # LSTM 输出
        lstm_out, (h_n, c_n) = self.lstm(x)
        # lstm_out shape: (batch_size, seq_len, hidden_size)

        # Attention 权重计算
        # (batch_size, seq_len, hidden_size) * (hidden_size, 1) -> (batch_size, seq_len, 1)
        attn_scores = torch.matmul(lstm_out, self.attention_weights)
        attn_weights = F.softmax(attn_scores, dim=1)

        # 加权求和
        context_vector = torch.sum(attn_weights * lstm_out, dim=1)
        # context_vector shape: (batch_size, hidden_size)

        # 分类输出
        logits = self.fc(context_vector)
        return logits


class LSTMModelWrapper:
    """
    LSTM 模型包装器，负责训练和推理
    """

    def __init__(self, input_size: int, config: Optional[Dict[str, Any]] = None):
        self.config = config or {
            "hidden_size": 128,
            "num_layers": 2,
            "dropout": 0.3,
            "num_classes": 3,
            "learning_rate": 0.001,
            "device": "cuda" if torch.cuda.is_available() else "cpu",
        }
        self.model = StockLSTM(
            input_size=input_size,
            hidden_size=self.config["hidden_size"],
            num_layers=self.config["num_layers"],
            dropout=self.config["dropout"],
            num_classes=self.config["num_classes"],
        ).to(self.config["device"])

        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=self.config["learning_rate"])
        self.criterion = nn.CrossEntropyLoss()

    def train_step(self, X_batch, y_batch):
        self.model.train()
        X_batch = torch.FloatTensor(X_batch).to(self.config["device"])
        y_batch = torch.LongTensor(y_batch).to(self.config["device"])

        self.optimizer.zero_grad()
        outputs = self.model(X_batch)
        loss = self.criterion(outputs, y_batch)
        loss.backward()
        self.optimizer.step()

        return loss.item()

    def predict(self, X):
        self.model.eval()
        with torch.no_grad():
            X = torch.FloatTensor(X).to(self.config["device"])
            outputs = self.model(X)
            probs = F.softmax(outputs, dim=1)
            preds = torch.argmax(probs, dim=1)
        return preds.cpu().numpy(), probs.cpu().numpy()

    def save(self, path: str):
        if not os.path.exists(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        torch.save(
            {
                "model_state_dict": self.model.state_dict(),
                "config": self.config,
                "input_size": self.model.lstm.input_size,
            },
            path,
        )

    @classmethod
    def load(cls, path: str):
        checkpoint = torch.load(path)
        wrapper = cls(input_size=checkpoint["input_size"], config=checkpoint["config"])
        wrapper.model.load_state_dict(checkpoint["model_state_dict"])
        return wrapper
