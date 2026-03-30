"""
参数优化器
网格搜索与贝叶斯优化
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from itertools import product
import pandas as pd
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
import time

from .engine import BacktestEngine

logger = logging.getLogger(__name__)


@dataclass
class OptimizationResult:
    """优化结果"""

    best_params: Dict[str, Any]
    best_score: float
    all_results: List[Dict[str, Any]]
    total_combinations: int
    time_elapsed: float


class GridOptimizer:
    """
    网格搜索优化器
    """

    def __init__(self, param_grid: Dict[str, List[Any]]):
        self.param_grid = param_grid
        self.param_names = list(param_grid.keys())
        self.combinations = list(product(*param_grid.values()))

    def _run_single_backtest(
        self, params: Dict[str, Any], data: pd.DataFrame, metric: str = "sharpe_ratio"
    ) -> Dict[str, Any]:
        """运行单个回测"""
        engine = BacktestEngine(
            {
                "initial_capital": 1000000,
                "commission_rate": params.get("commission_rate", 0.0003),
                "stamp_duty": params.get("stamp_duty", 0.001),
                "slippage": params.get("slippage", 0.001),
            }
        )

        class MockStrategy:
            def __init__(self, buy_threshold):
                self.buy_threshold = buy_threshold

            def get_signals(self, day_data):
                signals = {}
                for _, row in day_data.iterrows():
                    import random

                    if random.random() > (1 - self.buy_threshold):
                        signals[row["code"]] = {"recommendation": "BUY"}
                    elif random.random() < 0.3:
                        signals[row["code"]] = {"recommendation": "SELL"}
                return signals

        strategy = MockStrategy(params.get("buy_threshold", 0.3))
        results = engine.run_backtest(data, strategy)

        return {"params": params, "score": results.get(metric, 0), **results}

    def optimize(
        self,
        data: pd.DataFrame,
        metric: str = "sharpe_ratio",
        n_jobs: int = 1,
        verbose: bool = True,
    ) -> OptimizationResult:
        """执行网格搜索优化"""
        start_time = time.time()
        results = []

        if n_jobs == 1:
            for i, combo in enumerate(self.combinations):
                params = dict(zip(self.param_names, combo))
                result = self._run_single_backtest(params, data, metric)
                results.append(result)

                if verbose and (i + 1) % 10 == 0:
                    logger.info(f"进度: {i + 1}/{len(self.combinations)}")
        else:
            with ThreadPoolExecutor(max_workers=n_jobs) as executor:
                futures = []
                for combo in self.combinations:
                    params = dict(zip(self.param_names, combo))
                    future = executor.submit(self._run_single_backtest, params, data, metric)
                    futures.append(future)

                for i, future in enumerate(as_completed(futures)):
                    result = future.result()
                    results.append(result)

                    if verbose and (i + 1) % 10 == 0:
                        logger.info(f"进度: {i + 1}/{len(self.combinations)}")

        best_result = max(results, key=lambda x: x["score"])
        elapsed = time.time() - start_time

        if verbose:
            logger.info(f"优化完成: {len(results)} 个组合, 耗时 {elapsed:.2f}s")
            logger.info(f"最优参数: {best_result['params']}")
            logger.info(f"最优 {metric}: {best_result['score']:.4f}")

        return OptimizationResult(
            best_params=best_result["params"],
            best_score=best_result["score"],
            all_results=results,
            total_combinations=len(self.combinations),
            time_elapsed=elapsed,
        )
