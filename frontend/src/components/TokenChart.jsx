import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";

function TokenChart({ data, loading, error }) {
  if (loading && !data.length) {
    return (
      <div className="chart-message">
        Loading chart...
      </div>
    );
  }

  if (error) {
    return (
      <div className="widget-error">
        {error}
      </div>
    );
  }

  if (!data.length) {
    return (
      <div className="chart-message">
        No token activity for this period.
      </div>
    );
  }

  const formatted = data.map((item) => ({
    ...item,
    label: new Date(item.timestamp).toLocaleDateString(),
    tokens: Number(item.tokens || 0),
  }));

  return (
    <div className="chart-container">
      <ResponsiveContainer width="100%" height={320}>
        <AreaChart data={formatted}>
          <CartesianGrid strokeDasharray="3 3" />

          <XAxis
            dataKey="label"
            minTickGap={30}
          />

          <YAxis />

          <Tooltip
            formatter={(value) =>
              Number(value).toLocaleString()
            }
          />

          <Area
            type="monotone"
            dataKey="tokens"
            strokeWidth={2}
            fillOpacity={0.25}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

export default TokenChart;