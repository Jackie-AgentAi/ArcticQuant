import React from 'react';
import { Table } from '../common/Table';
import './PositionList.css';

interface Position {
  code: string;
  volume: number;
  cost_price: number;
  market_value: number;
  profit_loss: number;
  profit_pct: number;
}

interface PositionListProps {
  positions?: Position[];
}

export const PositionList: React.FC<PositionListProps> = ({
  positions = [
    { code: '600000.SH', volume: 10000, cost_price: 10.5, market_value: 110000, profit_loss: 5000, profit_pct: 4.76 },
    { code: '000001.SZ', volume: 5000, cost_price: 15.0, market_value: 80000, profit_loss: 5000, profit_pct: 6.67 },
  ],
}) => {
  const formatCurrency = (value: number) =>
    new Intl.NumberFormat('zh-CN', {
      style: 'currency',
      currency: 'CNY',
      minimumFractionDigits: 0,
    }).format(value);

  return (
    <div className="arctic-position-list">
      <div className="arctic-position-list__header">
        <span className="arctic-position-list__title">持仓</span>
        <span className="arctic-position-list__count">{positions.length} 只</span>
      </div>
      <Table
        columns={[
          {
            key: 'code',
            title: '股票',
            render: (v) => <span className="arctic-position-list__code">{v}</span>,
          },
          {
            key: 'volume',
            title: '数量',
            render: (v) => v.toLocaleString(),
            align: 'right',
          },
          {
            key: 'profit_pct',
            title: '收益率',
            render: (v) => (
              <span className={v >= 0 ? 'arctic-text--positive' : 'arctic-text--negative'}>
                {v >= 0 ? '+' : ''}{v.toFixed(2)}%
              </span>
            ),
            align: 'right',
          },
        ]}
        data={positions}
        pagination={false}
        pageSize={5}
        emptyText="暂无持仓"
      />
    </div>
  );
};
