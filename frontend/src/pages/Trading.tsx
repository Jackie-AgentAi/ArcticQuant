import React, { useState, useEffect } from 'react';
import { Card } from '../components/common/Card';
import { KLineChart } from '../components/charts/KLineChart';
import { Table } from '../components/common/Table';
import { Button } from '../components/common/Button';
import { Modal } from '../components/common/Modal';
import { SignalCard } from '../components/trading/SignalCard';
import { PositionList } from '../components/trading/PositionList';
import { OrderPanel } from '../components/trading/OrderPanel';
import './Trading.css';

interface Stock {
  code: string;
  name: string;
  price: number;
  change: number;
  change_pct: number;
}

interface AISignal {
  code: string;
  final_score: number;
  final_recommendation: string;
  confidence: number;
  agents: {
    factor: { score: number; recommendation: string };
    lstm: { score: number; recommendation: string };
    sentiment: { score: number; recommendation: string };
  };
}

export const Trading: React.FC = () => {
  const [selectedStock, setSelectedStock] = useState<string>('600519.SH');
  const [orderModalVisible, setOrderModalVisible] = useState(false);
  const [orderType, setOrderType] = useState<'BUY' | 'SELL'>('BUY');
  const [stockList, setStockList] = useState<Stock[]>([]);
  const [signal, setSignal] = useState<AISignal | null>(null);
  const [klineData, setKlineData] = useState<any[]>([]);

  useEffect(() => {
    // 模拟加载股票列表
    setStockList([
      { code: '600519.SH', name: '贵州茅台', price: 1850.25, change: 12.50, change_pct: 0.68 },
      { code: '300750.SZ', name: '宁德时代', price: 165.23, change: -2.15, change_pct: -1.28 },
      { code: '000001.SZ', name: '平安银行', price: 10.45, change: 0.05, change_pct: 0.48 },
      { code: '601318.SH', name: '中国平安', price: 42.10, change: 0.32, change_pct: 0.76 },
    ]);

    // 模拟K线数据
    const data = [];
    let price = selectedStock.startsWith('600519') ? 1800.0 : 100.0;
    for (let i = 0; i < 60; i++) {
      const date = new Date();
      date.setDate(date.getDate() - (60 - i));
      const change = (Math.random() - 0.48) * 0.5;
      price = price * (1 + change / 100);
      const open = price * (1 + (Math.random() - 0.5) * 0.01);
      const close = price;
      const high = Math.max(open, close) * (1 + Math.random() * 0.01);
      const low = Math.min(open, close) * (1 - Math.random() * 0.01);
      
      data.push({
        time: date.toISOString().split('T')[0],
        open: Number(open.toFixed(2)),
        high: Number(high.toFixed(2)),
        low: Number(low.toFixed(2)),
        close: Number(close.toFixed(2)),
        volume: Math.floor(1000000 + Math.random() * 500000),
      });
    }
    setKlineData(data);

    // 模拟AI信号
    setSignal({
      code: selectedStock,
      final_score: 0.78,
      final_recommendation: 'BUY',
      confidence: 0.88,
      agents: {
        factor: { score: 0.82, recommendation: 'BUY' },
        lstm: { score: 0.75, recommendation: 'BUY' },
        sentiment: { score: 0.65, recommendation: 'HOLD' },
      },
    });
  }, [selectedStock]);

  const handleOrder = (type: 'BUY' | 'SELL') => {
    setOrderType(type);
    setOrderModalVisible(true);
  };

  const formatPrice = (price: number) => `¥${price.toLocaleString(undefined, { minimumFractionDigits: 2 })}`;
  const formatChange = (change: number, pct: number) => (
    <span className={change >= 0 ? 'arctic-text--positive' : 'arctic-text--negative'}>
      {change >= 0 ? '+' : ''}{change.toFixed(2)} ({pct.toFixed(2)}%)
    </span>
  );

  return (
    <div className="trading-page">
      <div className="trading-page__header">
        <h1 className="trading-page__title">看盘交易</h1>
        <div className="trading-page__stock-info">
          <span className="trading-page__current-name">{stockList.find(s => s.code === selectedStock)?.name}</span>
          <span className="trading-page__current-code">{selectedStock}</span>
        </div>
      </div>

      <div className="trading-page__grid">
        <div className="trading-page__main">
          <Card className="trading-page__chart-card">
            <div className="trading-page__chart-header">
              <div className="trading-page__price-display">
                <span className="trading-page__price">{formatPrice(stockList.find(s => s.code === selectedStock)?.price || 0)}</span>
                <span className="trading-page__change">
                  {formatChange(
                    stockList.find(s => s.code === selectedStock)?.change || 0,
                    stockList.find(s => s.code === selectedStock)?.change_pct || 0
                  )}
                </span>
              </div>
              <div className="trading-page__chart-actions">
                <Button variant="primary" size="medium" onClick={() => handleOrder('BUY')}>
                  买入
                </Button>
                <Button variant="danger" size="medium" onClick={() => handleOrder('SELL')}>
                  卖出
                </Button>
              </div>
            </div>
            <div className="trading-page__chart-container">
              <KLineChart data={klineData} height={500} />
            </div>
          </Card>

          <Card title="持仓明细" className="trading-page__positions-card">
            <PositionList />
          </Card>
        </div>

        <div className="trading-page__sidebar">
          <Card title="股票池" className="trading-page__list-card">
            <Table
              columns={[
                { key: 'code', title: '代码' },
                { key: 'name', title: '名称' },
                {
                  key: 'price',
                  title: '价格',
                  render: (v) => formatPrice(v),
                  align: 'right',
                },
              ]}
              data={stockList}
              onRowClick={(record) => setSelectedStock(record.code)}
              striped={false}
            />
          </Card>

          <Card title="AI 智能分析" className="trading-page__signal-card">
            {signal && (
              <SignalCard
                code={signal.code}
                score={signal.final_score}
                recommendation={signal.final_recommendation}
                confidence={signal.confidence}
                agents={signal.agents}
              />
            )}
          </Card>
        </div>
      </div>

      <Modal
        visible={orderModalVisible}
        title={`${orderType === 'BUY' ? '买入' : '卖出'}委托`}
        onClose={() => setOrderModalVisible(false)}
        width={440}
      >
        <OrderPanel
          code={selectedStock}
          type={orderType}
          onSubmit={() => setOrderModalVisible(false)}
          onCancel={() => setOrderModalVisible(false)}
        />
      </Modal>
    </div>
  );
};
