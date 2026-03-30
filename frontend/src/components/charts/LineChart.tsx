import React, { useEffect, useRef } from 'react';
import { createChart, IChartApi, ISeriesApi } from 'lightweight-charts';
import './LineChart.css';

interface LineChartProps {
  data: {
    time: string;
    value: number;
  }[];
  width?: number | string;
  height?: number | string;
  color?: string;
  title?: string;
  showArea?: boolean;
}

export const LineChart: React.FC<LineChartProps> = ({
  data,
  width = '100%',
  height = 200,
  color = '#667eea',
  title,
  showArea = false,
}) => {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<ISeriesApi<'Line'> | null>(null);

  useEffect(() => {
    if (!chartContainerRef.current) return;

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { color: 'transparent' },
        textColor: '#999',
      },
      grid: {
        vertLines: { color: '#f0f2f5' },
        horzLines: { color: '#f0f2f5' },
      },
      width: typeof width === 'number' ? width : chartContainerRef.current.clientWidth,
      height: typeof height === 'number' ? height : 200,
      rightPriceScale: {
        scaleMargins: { top: 0.1, bottom: 0.1 },
      },
    });

    const lineSeries = chart.addLineSeries({
      color,
      lineWidth: 2,
      priceLineVisible: false,
      crosshairMarkerVisible: true,
    });

    if (showArea) {
      lineSeries.applyOptions({
        topColor: `${color}40`,
        bottomColor: `${color}00`,
      });
    }

    chartRef.current = chart;
    seriesRef.current = lineSeries;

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
  }, [color, width, height]);

  useEffect(() => {
    if (!seriesRef.current || data.length === 0) return;

    seriesRef.current.setData(data as any);
    chartRef.current?.timeScale().fitContent();
  }, [data]);

  return (
    <div className="arctic-linechart">
      {title && <div className="arctic-linechart__title">{title}</div>}
      <div ref={chartContainerRef} style={{ width, height }} />
    </div>
  );
};
