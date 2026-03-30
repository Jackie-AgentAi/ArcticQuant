import React, { useState } from 'react';
import { Button } from '../common/Button';
import './OrderPanel.css';

interface OrderPanelProps {
  code: string;
  type: 'BUY' | 'SELL';
  currentPrice?: number;
  onSubmit: (order: { code: string; type: string; price: number; volume: number }) => void;
  onCancel: () => void;
}

export const OrderPanel: React.FC<OrderPanelProps> = ({
  code,
  type,
  currentPrice = 10.55,
  onSubmit,
  onCancel,
}) => {
  const [price, setPrice] = useState(currentPrice.toFixed(2));
  const [volume, setVolume] = useState('');
  const [orderType, setOrderType] = useState<'LIMIT' | 'MARKET'>('LIMIT');

  const handleSubmit = () => {
    const vol = parseInt(volume, 10);
    if (isNaN(vol) || vol <= 0) {
      alert('请输入有效的数量');
      return;
    }

    onSubmit({
      code,
      type,
      price: parseFloat(price),
      volume: vol,
    });
  };

  const handleVolumeChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value.replace(/[^0-9]/g, '');
    setVolume(value);
  };

  const calculateAmount = () => {
    const vol = parseInt(volume, 10) || 0;
    const p = parseFloat(price) || 0;
    return (vol * p).toFixed(2);
  };

  const handleBuyAll = () => {
    // 模拟全部买入
    setVolume('1000');
  };

  const handleSellAll = () => {
    // 模拟全部卖出
    setVolume('1000');
  };

  return (
    <div className="arctic-order-panel">
      <div className="arctic-order-panel__type">
        <button
          className={`arctic-order-panel__type-btn ${orderType === 'LIMIT' ? 'active' : ''}`}
          onClick={() => setOrderType('LIMIT')}
        >
          限价
        </button>
        <button
          className={`arctic-order-panel__type-btn ${orderType === 'MARKET' ? 'active' : ''}`}
          onClick={() => setOrderType('MARKET')}
        >
          市价
        </button>
      </div>

      <div className="arctic-order-panel__field">
        <label className="arctic-order-panel__label">价格</label>
        <div className="arctic-order-panel__input-wrapper">
          <input
            type="number"
            className="arctic-order-panel__input"
            value={price}
            onChange={(e) => setPrice(e.target.value)}
            step="0.01"
            disabled={orderType === 'MARKET'}
          />
          <span className="arctic-order-panel__unit">¥</span>
        </div>
      </div>

      <div className="arctic-order-panel__field">
        <label className="arctic-order-panel__label">数量</label>
        <div className="arctic-order-panel__input-wrapper">
          <input
            type="text"
            className="arctic-order-panel__input"
            value={volume}
            onChange={handleVolumeChange}
            placeholder="请输入数量"
          />
          <span className="arctic-order-panel__unit">股</span>
        </div>
        <div className="arctic-order-panel__quick-btns">
          <button onClick={type === 'BUY' ? handleBuyAll : handleSellAll}>全部</button>
          <button onClick={() => setVolume('100')}>100</button>
          <button onClick={() => setVolume('500')}>500</button>
          <button onClick={() => setVolume('1000')}>1000</button>
        </div>
      </div>

      <div className="arctic-order-panel__summary">
        <div className="arctic-order-panel__summary-row">
          <span>可买/可卖</span>
          <span>10000股</span>
        </div>
        <div className="arctic-order-panel__summary-row">
          <span>委托金额</span>
          <span className="arctic-order-panel__amount">¥{calculateAmount()}</span>
        </div>
      </div>

      <div className="arctic-order-panel__actions">
        <Button variant="secondary" onClick={onCancel} fullWidth>
          取消
        </Button>
        <Button
          variant={type === 'BUY' ? 'success' : 'danger'}
          onClick={handleSubmit}
          fullWidth
        >
          {type === 'BUY' ? '买入' : '卖出'} {code}
        </Button>
      </div>
    </div>
  );
};
