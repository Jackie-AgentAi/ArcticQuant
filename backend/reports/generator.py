"""
报告生成器
生成 PDF/HTML 回测报告
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime, date
import json
import logging
from pathlib import Path

from .analyzer import PerformanceAnalyzer, PerformanceMetrics

logger = logging.getLogger(__name__)


@dataclass
class ReportConfig:
    """报告配置"""

    title: str = "ArcticQuant 回测报告"
    author: str = "ArcticQuant"
    include_charts: bool = True
    include_trades: bool = True
    include_monthly_returns: bool = True
    format: str = "html"  # html, markdown


class ReportGenerator:
    """
    报告生成器
    """

    def __init__(self, config: Optional[ReportConfig] = None):
        self.config = config or ReportConfig()

    def generate(
        self,
        backtest_result: Dict[str, Any],
        metrics: PerformanceMetrics,
        trades: List[Dict] = None,
        output_path: Optional[str] = None,
    ) -> str:
        """生成报告"""
        report_content = self._build_html(backtest_result, metrics, trades)

        if output_path:
            Path(output_path).write_text(report_content, encoding="utf-8")
            logger.info(f"报告已保存至: {output_path}")

        return report_content

    def _build_html(
        self,
        backtest_result: Dict[str, Any],
        metrics: PerformanceMetrics,
        trades: List[Dict] = None,
    ) -> str:
        """构建 HTML 报告"""
        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self.config.title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f7fa;
            color: #333;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 24px;
        }}
        .header h1 {{
            margin: 0 0 8px;
            font-size: 28px;
        }}
        .header .meta {{
            opacity: 0.9;
            font-size: 14px;
        }}
        .section {{
            background: white;
            border-radius: 12px;
            padding: 24px;
            margin-bottom: 24px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        .section h2 {{
            margin: 0 0 16px;
            font-size: 20px;
            color: #1a1a2e;
            border-bottom: 2px solid #f0f2f5;
            padding-bottom: 12px;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
        }}
        .metric-card {{
            background: #f5f7fa;
            border-radius: 8px;
            padding: 16px;
            text-align: center;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: 600;
            color: #667eea;
        }}
        .metric-value.positive {{ color: #26a69a; }}
        .metric-value.negative {{ color: #ef5350; }}
        .metric-label {{
            font-size: 13px;
            color: #666;
            margin-top: 4px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 16px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #f0f2f5;
        }}
        th {{
            background: #fafbfc;
            font-weight: 600;
            color: #666;
        }}
        .positive {{ color: #26a69a; }}
        .negative {{ color: #ef5350; }}
        .footer {{
            text-align: center;
            color: #999;
            font-size: 13px;
            margin-top: 32px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>{self.config.title}</h1>
        <div class="meta">
            生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} | 
            回测期间: {backtest_result.get("start_date", "-")} 至 {backtest_result.get("end_date", "-")}
        </div>
    </div>

    <div class="section">
        <h2>📊 收益概览</h2>
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value {"positive" if metrics.total_return >= 0 else "negative"}">
                    {metrics.total_return * 100:.2f}%
                </div>
                <div class="metric-label">总收益</div>
            </div>
            <div class="metric-card">
                <div class="metric-value {"positive" if metrics.annual_return >= 0 else "negative"}">
                    {metrics.annual_return * 100:.2f}%
                </div>
                <div class="metric-label">年化收益</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">
                    {metrics.sharpe_ratio:.2f}
                </div>
                <div class="metric-label">夏普比率</div>
            </div>
            <div class="metric-card">
                <div class="metric-value negative">
                    {metrics.max_drawdown * 100:.2f}%
                </div>
                <div class="metric-label">最大回撤</div>
            </div>
        </div>
    </div>

    <div class="section">
        <h2>📈 风险指标</h2>
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">
                    {metrics.volatility * 100:.2f}%
                </div>
                <div class="metric-label">年化波动率</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">
                    {metrics.sortino_ratio:.2f}
                </div>
                <div class="metric-label">索提诺比率</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">
                    {metrics.calmar_ratio:.2f}
                </div>
                <div class="metric-label">卡玛比率</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">
                    {metrics.max_drawdown_duration}天
                </div>
                <div class="metric-label">最大回撤持续</div>
            </div>
        </div>
    </div>

    <div class="section">
        <h2>🎯 交易统计</h2>
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">
                    {metrics.total_trades}
                </div>
                <div class="metric-label">总交易次数</div>
            </div>
            <div class="metric-card">
                <div class="metric-value positive">
                    {metrics.win_rate * 100:.2f}%
                </div>
                <div class="metric-label">胜率</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">
                    {metrics.profit_factor:.2f}
                </div>
                <div class="metric-label">盈亏比</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">
                    {metrics.max_consecutive_wins}/{metrics.max_consecutive_losses}
                </div>
                <div class="metric-label">最大连赢/连亏</div>
            </div>
        </div>
    </div>

    {self._build_monthly_returns_section(metrics.monthly_returns) if self.config.include_monthly_returns else ""}
    
    {self._build_trades_section(trades) if self.config.include_trades and trades else ""}

    <div class="footer">
        <p>Generated by ArcticQuant | {self.config.author}</p>
    </div>
</body>
</html>
"""
        return html

    def _build_monthly_returns_section(self, monthly_returns: Dict[str, float]) -> str:
        """构建月度收益 section"""
        rows = ""
        for month, ret in sorted(monthly_returns.items()):
            color_class = "positive" if ret >= 0 else "negative"
            rows += f"""
            <tr>
                <td>{month}</td>
                <td class="{color_class}">{ret * 100:.2f}%</td>
            </tr>
            """

        return f"""
    <div class="section">
        <h2>📅 月度收益</h2>
        <table>
            <thead>
                <tr>
                    <th>月份</th>
                    <th>收益率</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
    </div>
        """

    def _build_trades_section(self, trades: List[Dict]) -> str:
        """构建交易记录 section"""
        rows = ""
        for i, trade in enumerate(trades[:50]):  # 只显示前50笔
            profit = trade.get("profit", 0)
            color_class = "positive" if profit >= 0 else "negative"
            rows += f"""
            <tr>
                <td>{i + 1}</td>
                <td>{trade.get("code", "-")}</td>
                <td>{trade.get("direction", "-")}</td>
                <td>{trade.get("entry_price", "-")}</td>
                <td>{trade.get("exit_price", "-")}</td>
                <td class="{color_class}">{profit:.2f}</td>
            </tr>
            """

        return f"""
    <div class="section">
        <h2>📝 交易记录 (前50笔)</h2>
        <table>
            <thead>
                <tr>
                    <th>#</th>
                    <th>股票</th>
                    <th>方向</th>
                    <th>入场价</th>
                    <th>出场价</th>
                    <th>盈亏</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
    </div>
        """

    def generate_markdown(
        self,
        backtest_result: Dict[str, Any],
        metrics: PerformanceMetrics,
        output_path: Optional[str] = None,
    ) -> str:
        """生成 Markdown 报告"""
        md = f"""# {self.config.title}

**生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**回测期间**: {backtest_result.get("start_date", "-")} 至 {backtest_result.get("end_date", "-")}

## 收益概览

| 指标 | 值 |
|------|-----|
| 总收益 | {metrics.total_return * 100:.2f}% |
| 年化收益 | {metrics.annual_return * 100:.2f}% |
| 夏普比率 | {metrics.sharpe_ratio:.2f} |
| 最大回撤 | {metrics.max_drawdown * 100:.2f}% |

## 风险指标

| 指标 | 值 |
|------|-----|
| 年化波动率 | {metrics.volatility * 100:.2f}% |
| 索提诺比率 | {metrics.sortino_ratio:.2f} |
| 卡玛比率 | {metrics.calmar_ratio:.2f} |
| 最大回撤持续 | {metrics.max_drawdown_duration}天 |

## 交易统计

| 指标 | 值 |
|------|-----|
| 总交易次数 | {metrics.total_trades} |
| 胜率 | {metrics.win_rate * 100:.2f}% |
| 盈亏比 | {metrics.profit_factor:.2f} |
| 平均盈利 | {metrics.avg_win:.2f} |
| 平均亏损 | {metrics.avg_loss:.2f} |

---
*Generated by ArcticQuant*
"""

        if output_path:
            Path(output_path).write_text(md, encoding="utf-8")
            logger.info(f"Markdown 报告已保存至: {output_path}")

        return md
