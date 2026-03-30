import React, { useEffect, useRef } from 'react';
import { createChart, IChartApi, ISeriesApi, CandlestickData } from 'lightweight-charts';
import './KLineChart.css';

interface KLineChartProps {
  data: {
    time: string;
    open: number;
    high: number;
    low: number;
    close: number;
    volume?: number;
  }[];
  width?: number | string;
  height?: number | string;
  symbol?: string;
  onClick?: (param: any) => void;
}

export const KLineChart: React.FC<KLineChartProps> = ({
  data,
  width = '100%',
  height = 400,
  symbol = '',
  onClick,
}) => {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<ISeriesApi<'Candlestick'> | null>(null);
  const volumeSeriesRef = useRef<ISeriesApi<'Histogram'> | null>(null);

  useEffect(() => {
    if (!chartContainerRef.current) return;

    // 创建图表
    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { color: '#1a1a2e' },
        textColor: '#d1d4dc',
      },
      grid: {
        vertLines: { color: '#2a2a3e' },
        horzLines: { color: '#2a2a3e' },
      },
      width: typeof width === 'number' ? width : chartContainerRef.current.clientWidth,
      height: typeof height === 'number' ? height : 400,
      timeScale: {
        timeVisible: true,
        secondsVisible: false,
      },
    });

    // 添加K线系列
    const candlestickSeries = chart.addCandlestickSeries({
      upColor: '#26a69a',
      downColor: '#ef5350',
      borderVisible: false,
      wickUpColor: '#26a69a',
      wickDownColor: '#ef5350',
    });

    // 添加成交量系列
    const volumeSeries = chart.addHistogramSeries({
      color: '#26a69a',
      priceFormat: {
        type: 'volume',
      },
      priceScaleId: '',
    });

    chartRef.current = chart;
    seriesRef.current = candlestickSeries;
    volumeSeriesRef.current = volumeSeries;

    // 处理点击事件
    chart.subscribeClick((param) => {
      if (param.time && param.point) {
        onClick?.(param);
      }
    });

    // 自适应宽度
    const handleResize = () => {
      if (chartContainerRef.current) {
        chart.applyOptions({
          width: chartContainerRef.current.clientWidth,
        });
      }
    };

    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
    };
  }, []);

  // 更新数据
  useEffect(() => {
    if (!seriesRef.current || !volumeSeriesRef.current || data.length === 0) return;

    // 转换数据格式
    const candleData: CandlestickData[] = data.map((item) => ({
      time: item.time as any,
      open: item.open,
      high: item.high,
      low: item.low,
      close: item.close,
    }));

    const volumeData = data.map((item) => ({
      time: item.time as any,
      value: item.volume || 0,
      color: item.close >= item.open ? '#26a69a40' : '#ef535040',
    }));

    seriesRef.current.setData(candleData);
    volumeSeriesRef.current.setData(volumeData);

    // 自动缩放
    chartRef.current?.timeScale().fitContent();
  }, [data]);

  return (
    <div className="arctic-klinechart">
      {symbol && <div className="arctic-klinechart__title">{symbol}</div>}
      <div ref={chartContainerRef} style={{ width, height }} />
    </div>
  );
};
