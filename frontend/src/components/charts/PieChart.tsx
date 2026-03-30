import React from 'react';
import { PieChart as RechartsPie, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import './PieChart.css';

interface PieChartProps {
  data: {
    name: string;
    value: number;
    color?: string;
  }[];
  width?: number | string;
  height?: number | string;
  title?: string;
  showLegend?: boolean;
  innerRadius?: number;
  outerRadius?: number;
}

const COLORS = ['#667eea', '#26a69a', '#ef5350', '#ffa726', '#ab47bc', '#29b6f6', '#ff7043', '#66bb6a'];

export const PieChart: React.FC<PieChartProps> = ({
  data,
  width = '100%',
  height = 300,
  title,
  showLegend = true,
  innerRadius = 0,
  outerRadius = 80,
}) => {
  const formattedData = data.map((item, index) => ({
    ...item,
    color: item.color || COLORS[index % COLORS.length],
  }));

  const total = data.reduce((sum, item) => sum + item.value, 0);

  return (
    <div className="arctic-piechart">
      {title && <div className="arctic-piechart__title">{title}</div>}
      <ResponsiveContainer width={width} height={height}>
        <RechartsPie>
          <Pie
            data={formattedData}
            cx="50%"
            cy="50%"
            innerRadius={innerRadius}
            outerRadius={outerRadius}
            paddingAngle={2}
            dataKey="value"
            label={({ name, percent }) => `${name} ${(percent * 100).toFixed(1)}%`}
          >
            {formattedData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip
            formatter={(value: number) => [value.toLocaleString(), '']}
            contentStyle={{
              background: '#fff',
              border: 'none',
              borderRadius: '8px',
              boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
            }}
          />
          {showLegend && (
            <Legend
              formatter={(value) => <span style={{ color: '#666', fontSize: '13px' }}>{value}</span>}
            />
          )}
        </RechartsPie>
      </ResponsiveContainer>
      {innerRadius > 0 && (
        <div className="arctic-piechart__total">
          <span className="arctic-piechart__total-label">总计</span>
          <span className="arctic-piechart__total-value">{total.toLocaleString()}</span>
        </div>
      )}
    </div>
  );
};
