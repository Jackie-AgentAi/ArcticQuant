"""
回测引擎
事件驱动的回测系统，模拟真实交易环境
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime, date
from enum import Enum
import pandas as pd
import numpy as np
import logging


class OrderDirection(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(Enum):
    PENDING = "PENDING"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


@dataclass
class Order:
    order_id: str
    code: str
    direction: OrderDirection
    price: float
    volume: int
    status: OrderStatus = OrderStatus.PENDING
    filled_price: float = 0.0
    filled_volume: int = 0
    commission: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Trade:
    trade_id: str
    order_id: str
    code: str
    direction: OrderDirection
    price: float
    volume: int
    commission: float
    timestamp: datetime


@dataclass
class Position:
    code: str
    volume: int = 0
    cost_price: float = 0.0
    market_value: float = 0.0
    profit_loss: float = 0.0


class BacktestEngine:
    """
    事件驱动回测引擎
    """

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {
            "initial_capital": 1000000,
            "commission_rate": 0.0003,  # 万三佣金
            "stamp_duty": 0.001,  # 千一印花税(卖出时收取)
            "slippage": 0.001,  # 滑点
        }

        self.capital = self.config["initial_capital"]
        self.positions: Dict[str, Position] = {}
        self.orders: List[Order] = []
        self.trades: List[Trade] = []
        self.daily_records: List[Dict] = []

        self.current_date: Optional[date] = None
        self.current_price: Dict[str, float] = {}

    def on_data(self, date: date, data: pd.DataFrame, signals: Dict[str, Any]):
        """
        处理每日数据事件
        """
        self.current_date = date
        self.current_price = dict(zip(data["code"], data["close"]))

        # 1. 更新持仓市值和盈亏
        self._update_positions()

        # 2. 处理订单
        self._process_orders(date, data)

        # 3. 生成新订单(根据信号)
        self._generate_orders(signals, data)

        # 4. 记录每日净值
        self._record_daily(date)

    def _update_positions(self):
        """更新所有持仓的市值和盈亏"""
        for code, pos in self.positions.items():
            if code in self.current_price:
                pos.market_value = pos.volume * self.current_price[code]
                if pos.cost_price > 0:
                    pos.profit_loss = (self.current_price[code] - pos.cost_price) * pos.volume

    def _process_orders(self, date: date, data: pd.DataFrame):
        """处理挂单"""
        price_map = dict(zip(data["code"], data["close"]))

        for order in self.orders:
            if order.status != OrderStatus.PENDING:
                continue

            current_price = price_map.get(order.code)
            if current_price is None:
                continue

            # 考虑滑点
            exec_price = (
                current_price * (1 - self.config["slippage"])
                if order.direction == OrderDirection.BUY
                else current_price * (1 + self.config["slippage"])
            )

            # 模拟成交
            if order.direction == OrderDirection.BUY and self.capital >= exec_price * order.volume:
                self._execute_buy(order, exec_price)
            elif (
                order.direction == OrderDirection.SELL
                and self.positions.get(order.code, Position(order.code)).volume >= order.volume
            ):
                self._execute_sell(order, exec_price, date)

    def _execute_buy(self, order: Order, price: float):
        """执行买入"""
        cost = price * order.volume
        commission = cost * self.config["commission_rate"]

        self.capital -= cost + commission
        order.status = OrderStatus.FILLED
        order.filled_price = price
        order.filled_volume = order.volume
        order.commission = commission

        # 更新持仓
        if order.code not in self.positions:
            self.positions[order.code] = Position(order.code)

        pos = self.positions[order.code]
        total_cost = pos.cost_price * pos.volume + price * order.volume
        pos.volume += order.volume
        pos.cost_price = total_cost / pos.volume

        # 记录成交
        self.trades.append(
            Trade(
                trade_id=f"t_{order.order_id}",
                order_id=order.order_id,
                code=order.code,
                direction=OrderDirection.BUY,
                price=price,
                volume=order.volume,
                commission=commission,
                timestamp=datetime.now(),
            )
        )

    def _execute_sell(self, order: Order, price: float, date: date):
        """执行卖出"""
        revenue = price * order.volume
        commission = revenue * self.config["commission_rate"]
        stamp_duty = revenue * self.config["stamp_duty"]  # 卖出收印花税
        total_cost = commission + stamp_duty

        self.capital += revenue - total_cost
        order.status = OrderStatus.FILLED
        order.filled_price = price
        order.filled_volume = order.volume
        order.commission = commission

        # 更新持仓
        pos = self.positions[order.code]
        pos.volume -= order.volume

        # 记录成交
        self.trades.append(
            Trade(
                trade_id=f"t_{order.order_id}",
                order_id=order.order_id,
                code=order.code,
                direction=OrderDirection.SELL,
                price=price,
                volume=order.volume,
                commission=total_cost,
                timestamp=datetime.now(),
            )
        )

        if pos.volume == 0:
            del self.positions[order.code]

    def _generate_orders(self, signals: Dict[str, Any], data: pd.DataFrame):
        """根据信号生成订单"""
        for code, signal in signals.items():
            if signal.get("recommendation") == "BUY" and code not in self.positions:
                self._create_order(code, OrderDirection.BUY, data)
            elif signal.get("recommendation") == "SELL" and code in self.positions:
                self._create_order(code, OrderDirection.SELL, data)

    def _create_order(self, code: str, direction: OrderDirection, data: pd.DataFrame):
        """创建订单"""
        price_map = dict(zip(data["code"], data["close"]))
        price = price_map.get(code, 0)

        if price <= 0:
            return

        # 根据资金和配置决定仓位
        if direction == OrderDirection.BUY:
            volume = int(self.capital * 0.1 / price / 100) * 100  # 10%仓位
        else:
            volume = self.positions[code].volume

        if volume <= 0:
            return

        order = Order(
            order_id=f"o_{len(self.orders)}",
            code=code,
            direction=direction,
            price=price,
            volume=volume,
        )
        self.orders.append(order)

    def _record_daily(self, date: date):
        """记录每日净值"""
        total_market_value = sum(p.market_value for p in self.positions.values())
        total_asset = self.capital + total_market_value

        self.daily_records.append(
            {
                "date": date,
                "nav": total_asset / self.config["initial_capital"],
                "total_asset": total_asset,
                "capital": self.capital,
                "market_value": total_market_value,
                "positions": len(self.positions),
            }
        )

    def run_backtest(self, data: pd.DataFrame, strategy) -> Dict[str, Any]:
        """
        运行回测
        """
        # 按日期分组处理
        dates = data["trade_date"].unique()

        for d in dates:
            day_data = data[data["trade_date"] == d]
            if day_data.empty:
                continue

            # 获取当日信号
            signals = strategy.get_signals(day_data)

            # 引擎处理
            self.on_data(d, day_data, signals)

        return self.get_results()

    def get_results(self) -> Dict[str, Any]:
        """获取回测结果"""
        df = pd.DataFrame(self.daily_records)

        # 计算指标
        if df.empty:
            return {}

        nav = df["nav"]
        returns = nav.pct_change().dropna()

        total_return = (nav.iloc[-1] - 1) * 100 if len(nav) > 0 else 0
        annual_return = total_return / (len(df) / 252) if len(df) > 0 else 0
        volatility = returns.std() * np.sqrt(252) * 100
        sharpe = (annual_return - 4) / volatility if volatility > 0 else 0  # 假设无风险利率4%
        max_drawdown = ((nav.cummax() - nav) / nav.cummax()).max() * 100

        return {
            "total_return": total_return,
            "annual_return": annual_return,
            "volatility": volatility,
            "sharpe_ratio": sharpe,
            "max_drawdown": max_drawdown,
            "final_nav": nav.iloc[-1] if len(nav) > 0 else 1.0,
            "total_trades": len(self.trades),
            "daily_records": df.to_dict("records"),
        }
