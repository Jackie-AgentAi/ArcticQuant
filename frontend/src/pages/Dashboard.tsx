import React, { useEffect, useState } from 'react';
import { Card } from '../components/common/Card';
import { LineChart } from '../components/charts/LineChart';
import { PieChart } from '../components/charts/PieChart';
import { Table } from '../components/common/Table';
import { Button } from '../components/common/Button';
import './Dashboard.css';

interface AccountData {
  total_asset: number;
  available_cash: number;
  market_value: number;
  total_profit: number;
}

interface Position {
  code: string;
  volume: number;
  cost_price: number;
  market_value: number;
  profit_loss: number;
  profit_pct: number;
}

const Dashboard: React.FC = () => {
  const [account, setAccount] = useState<AccountData | null>(null);
  const [positions, setPositions] = useState<Position[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // 模拟加载数据
    const fetchData = async () => {
      setLoading(true);
      // 模拟 API 调用
      await new Promise((resolve) => setTimeout(resolve, 500));
      
      setAccount({
        total_asset: 1250000,
        available_cash: 450000,
        market_value: 800000,
        total_profit: 250000,
      });

      setPositions([
        { code: '600000.SH', volume: 10000, cost_price: 10.5, market_value: 110000, profit_loss: 5000, profit_pct: 4.76 },
        { code: '000001.SZ', volume: 5000, cost_price: 15.0, market_value: 80000, profit_loss: 5000, profit_pct: 6.67 },
        { code: '000002.SZ', volume: 2000, cost_price: 50.0, market_value: 90000, profit_loss: -10000, profit_pct: -10.0 },
      ]);

      setLoading(false);
    };

    fetchData();
  }, []);

  const positionPieData = positions.map((p) => ({
    name: p.code.split('.')[0],
    value: p.market_value,
  }));

  const navData = Array.from({ length: 30 }, (_, i) => ({
    time: new Date(Date.now() - (29 - i) * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    value: 1.0 + Math.random() * 0.25,
  }));

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('zh-CN', {
      style: 'currency',
      currency: 'CNY',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value);
  };

  const formatPercent = (value: number) => {
    return `${value >= 0 ? '+' : ''}${value.toFixed(2)}%`;
  };

  return (
    <div className="dashboard">
      <div className="dashboard__header">
        <h1 className="dashboard__title">仪表盘</h1>
        <div className="dashboard__actions">
          <Button variant="primary" size="small">刷新数据</Button>
        </div>
      </div>

      <div className="dashboard__stats">
        <Card className="dashboard__stat-card">
          <div className="dashboard__stat-label">总资产</div>
          <div className="dashboard__stat-value dashboard__stat-value--large">
            {account ? formatCurrency(account.total_asset) : '--'}
          </div>
          <div className="dashboard__stat-change dashboard__stat-change--positive">
            {account ? formatPercent((account.total_profit / (account.total_asset - account.total_profit)) * 100) : '--'}
          </div>
        </Card>

        <Card className="dashboard__stat-card">
          <div className="dashboard__stat-label">可用资金</div>
          <div className="dashboard__stat-value">
            {account ? formatCurrency(account.available_cash) : '--'}
          </div>
        </Card>

        <Card className="dashboard__stat-card">
          <div className="dashboard__stat-label">持仓市值</div>
          <div className="dashboard__stat-value">
            {account ? formatCurrency(account.market_value) : '--'}
          </div>
        </Card>

        <Card className="dashboard__stat-card">
          <div className="dashboard__stat-label">累计盈亏</div>
          <div className={`dashboard__stat-value ${account && account.total_profit >= 0 ? 'dashboard__stat-value--positive' : 'dashboard__stat-value--negative'}`}>
            {account ? formatCurrency(account.total_profit) : '--'}
          </div>
        </Card>
      </div>

      <div className="dashboard__charts">
        <Card title="净值曲线" className="dashboard__chart-card">
          <LineChart
            data={navData}
            height={250}
            color="#667eea"
            showArea
          />
        </Card>

        <Card title="持仓分布" className="dashboard__chart-card">
          <PieChart
            data={positionPieData}
            height={250}
            innerRadius={50}
            outerRadius={80}
          />
        </Card>
      </div>

      <Card title="当前持仓" className="dashboard__positions-card">
        <Table
          columns={[
            { key: 'code', title: '股票代码' },
            { key: 'volume', title: '持仓数量', render: (v) => v.toLocaleString() },
            { key: 'cost_price', title: '成本价', render: (v) => `¥${v.toFixed(2)}` },
            { key: 'market_value', title: '市值', render: (v) => formatCurrency(v) },
            {
              key: 'profit_loss',
              title: '盈亏',
              render: (v, record) => (
                <span className={v >= 0 ? 'arctic-text--positive' : 'arctic-text--negative'}>
                  {formatCurrency(v)}
                </span>
              ),
            },
            {
              key: 'profit_pct',
              title: '收益率',
              render: (v) => (
                <span className={v >= 0 ? 'arctic-text--positive' : 'arctic-text--negative'}>
                  {formatPercent(v)}
                </span>
              ),
            },
          ]}
          data={positions}
          loading={loading}
          onRowClick={(record) => console.log('Clicked:', record)}
        />
      </Card>
    </div>
  );
};

export default Dashboard;
