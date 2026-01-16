import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar
} from 'recharts';

const COLORS = {
  quantum: '#7c3aed',
  cyan: '#06b6d4',
  success: '#10b981',
  warning: '#f59e0b',
  danger: '#ef4444',
  gold: '#d4af37'
};

const customTooltipStyle = {
  backgroundColor: 'rgba(20, 20, 30, 0.95)',
  border: '1px solid rgba(255, 255, 255, 0.1)',
  borderRadius: '8px',
  padding: '12px',
  boxShadow: '0 10px 30px rgba(0, 0, 0, 0.5)'
};

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;

  return (
    <div style={customTooltipStyle}>
      <p style={{ color: '#a1a1aa', fontSize: '12px', marginBottom: '8px' }}>{label}</p>
      {payload.map((entry, index) => (
        <p key={index} style={{ color: entry.color, fontSize: '14px', fontWeight: 500 }}>
          {entry.name}: {typeof entry.value === 'number' ? entry.value.toLocaleString() : entry.value}
        </p>
      ))}
    </div>
  );
};

export function LineChartComponent({ data, lines, height = 300, showGrid = true, showLegend = true }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
        {showGrid && <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />}
        <XAxis
          dataKey="name"
          stroke="#52525b"
          tick={{ fill: '#71717a', fontSize: 12 }}
          axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
        />
        <YAxis
          stroke="#52525b"
          tick={{ fill: '#71717a', fontSize: 12 }}
          axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
        />
        <Tooltip content={<CustomTooltip />} />
        {showLegend && <Legend wrapperStyle={{ paddingTop: '20px' }} />}
        {lines.map((line, index) => (
          <Line
            key={line.dataKey}
            type="monotone"
            dataKey={line.dataKey}
            name={line.name || line.dataKey}
            stroke={line.color || Object.values(COLORS)[index]}
            strokeWidth={2}
            dot={{ fill: line.color || Object.values(COLORS)[index], strokeWidth: 2, r: 4 }}
            activeDot={{ r: 6, strokeWidth: 2 }}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}

export function AreaChartComponent({ data, areas, height = 300, showGrid = true, stacked = false }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
        {showGrid && <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />}
        <XAxis
          dataKey="name"
          stroke="#52525b"
          tick={{ fill: '#71717a', fontSize: 12 }}
        />
        <YAxis
          stroke="#52525b"
          tick={{ fill: '#71717a', fontSize: 12 }}
        />
        <Tooltip content={<CustomTooltip />} />
        {areas.map((area, index) => (
          <Area
            key={area.dataKey}
            type="monotone"
            dataKey={area.dataKey}
            name={area.name || area.dataKey}
            stroke={area.color || Object.values(COLORS)[index]}
            fill={area.color || Object.values(COLORS)[index]}
            fillOpacity={0.2}
            strokeWidth={2}
            stackId={stacked ? 'stack' : undefined}
          />
        ))}
      </AreaChart>
    </ResponsiveContainer>
  );
}

export function BarChartComponent({ data, bars, height = 300, showGrid = true, horizontal = false, stacked = false }) {
  const ChartComponent = horizontal ? BarChart : BarChart;

  return (
    <ResponsiveContainer width="100%" height={height}>
      <ChartComponent
        data={data}
        layout={horizontal ? 'vertical' : 'horizontal'}
        margin={{ top: 5, right: 30, left: horizontal ? 100 : 20, bottom: 5 }}
      >
        {showGrid && <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />}
        {horizontal ? (
          <>
            <XAxis type="number" stroke="#52525b" tick={{ fill: '#71717a', fontSize: 12 }} />
            <YAxis dataKey="name" type="category" stroke="#52525b" tick={{ fill: '#71717a', fontSize: 12 }} width={90} />
          </>
        ) : (
          <>
            <XAxis dataKey="name" stroke="#52525b" tick={{ fill: '#71717a', fontSize: 12 }} />
            <YAxis stroke="#52525b" tick={{ fill: '#71717a', fontSize: 12 }} />
          </>
        )}
        <Tooltip content={<CustomTooltip />} />
        {bars.map((bar, index) => (
          <Bar
            key={bar.dataKey}
            dataKey={bar.dataKey}
            name={bar.name || bar.dataKey}
            fill={bar.color || Object.values(COLORS)[index]}
            radius={[4, 4, 0, 0]}
            stackId={stacked ? 'stack' : undefined}
          />
        ))}
      </ChartComponent>
    </ResponsiveContainer>
  );
}

export function PieChartComponent({ data, height = 300, innerRadius = 0, showLabels = true, showLegend = true }) {
  const colors = [COLORS.quantum, COLORS.cyan, COLORS.success, COLORS.warning, COLORS.danger, COLORS.gold];

  return (
    <ResponsiveContainer width="100%" height={height}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={innerRadius}
          outerRadius={80}
          paddingAngle={2}
          dataKey="value"
          label={showLabels ? ({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%` : false}
          labelLine={showLabels}
        >
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={entry.color || colors[index % colors.length]} />
          ))}
        </Pie>
        <Tooltip content={<CustomTooltip />} />
        {showLegend && <Legend />}
      </PieChart>
    </ResponsiveContainer>
  );
}

export function RadarChartComponent({ data, dataKeys, height = 300 }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <RadarChart cx="50%" cy="50%" outerRadius="80%" data={data}>
        <PolarGrid stroke="rgba(255,255,255,0.1)" />
        <PolarAngleAxis dataKey="subject" tick={{ fill: '#71717a', fontSize: 12 }} />
        <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: '#71717a', fontSize: 10 }} />
        {dataKeys.map((key, index) => (
          <Radar
            key={key.dataKey}
            name={key.name || key.dataKey}
            dataKey={key.dataKey}
            stroke={key.color || Object.values(COLORS)[index]}
            fill={key.color || Object.values(COLORS)[index]}
            fillOpacity={0.3}
          />
        ))}
        <Tooltip content={<CustomTooltip />} />
        <Legend />
      </RadarChart>
    </ResponsiveContainer>
  );
}

export { COLORS };
