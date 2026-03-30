"""
FinBERT 金融情绪分析实现
"""

from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from torch.nn.functional import softmax
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """
    基于 FinBERT 的金融文本情绪分析器
    """

    def __init__(self, model_name: str = "valuesimplex-ai-lab/FinBERT2"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.label_map = {0: "negative", 1: "neutral", 2: "positive"}

    def initialize(self):
        """加载模型和分词器"""
        try:
            logger.info(f"正在加载 FinBERT 模型: {self.model_name}")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(
                self.model_name, num_labels=3
            ).to(self.device)
            self.model.eval()
            logger.info("FinBERT 模型加载成功")
            return True
        except Exception as e:
            logger.error(f"FinBERT 加载失败: {e}")
            return False

    def analyze(self, texts: List[str]) -> List[Dict[str, Any]]:
        """分析文本情绪"""
        if self.model is None or self.tokenizer is None:
            if not self.initialize():
                return []

        inputs = self.tokenizer(
            texts, return_tensors="pt", padding=True, truncation=True, max_length=512
        ).to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = softmax(outputs.logits, dim=1)
            preds = torch.argmax(probs, dim=1)

        results = []
        for i, text in enumerate(texts):
            p = probs[i].cpu().numpy()
            # 情绪得分计算: (pos_prob - neg_prob) -> [-1, 1]
            score = float(p[2] - p[0])

            results.append(
                {
                    "text": text[:100] + "..." if len(text) > 100 else text,
                    "label": self.label_map[preds[i].item()],
                    "score": score,
                    "confidence": float(p[preds[i].item()]),
                    "probs": {
                        "negative": float(p[0]),
                        "neutral": float(p[1]),
                        "positive": float(p[2]),
                    },
                }
            )

        return results

    def get_aggregate_score(self, texts: List[str]) -> Dict[str, Any]:
        """对一组文本计算加权平均情绪得分"""
        if not texts:
            return {"score": 0.0, "count": 0, "confidence": 0.0}

        results = self.analyze(texts)
        scores = [r["score"] for r in results]
        confidences = [r["confidence"] for r in results]

        avg_score = sum(scores) / len(scores)
        avg_conf = sum(confidences) / len(confidences)

        return {
            "score": avg_score,
            "count": len(texts),
            "confidence": avg_conf,
            "details": results[:5],  # 返回前5个样本详情
        }
