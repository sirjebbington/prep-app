export interface BarChartDatum {
  label: string;
  value: number;
  tooltip?: string;
}

interface SimpleBarChartProps {
  data: BarChartDatum[];
  height?: number;
  barColorClass?: string;
  unit?: string;
  emptyText?: string;
}

export function SimpleBarChart({
  data,
  height = 156,
  barColorClass = 'fill-teal-600 dark:fill-teal-400',
  unit = '',
  emptyText = 'No activity yet',
}: SimpleBarChartProps) {
  if (data.length === 0) {
    return (
      <div className="py-8 text-center text-sm text-stone-500 dark:text-stone-400">
        {emptyText}
      </div>
    );
  }

  const maxVal = Math.max(1, ...data.map((d) => d.value));
  const chartHeight = height - 30;
  const viewWidth = Math.max(320, data.length * 36);
  const gap = 8;
  const barWidth = Math.max(10, (viewWidth - gap * (data.length + 1)) / data.length);

  return (
    <div className="w-full overflow-x-auto">
      <svg
        viewBox={`0 0 ${viewWidth} ${height}`}
        className="w-full h-auto min-w-[280px]"
        role="img"
        aria-label="Activity bar chart"
      >
        {/* Horizontal subtle grid lines */}
        {[0.25, 0.5, 0.75, 1].map((ratio) => {
          const y = chartHeight - ratio * (chartHeight - 16);
          return (
            <line
              key={ratio}
              x1={0}
              x2={viewWidth}
              y1={y}
              y2={y}
              stroke="currentColor"
              strokeDasharray="3 3"
              className="text-stone-200 dark:text-stone-800"
              strokeWidth="1"
            />
          );
        })}

        {data.map((d, idx) => {
          const x = gap + idx * (barWidth + gap);
          const barH = d.value > 0 ? Math.max(4, (d.value / maxVal) * (chartHeight - 18)) : 2;
          const y = chartHeight - barH;
          return (
            <g key={`${d.label}-${idx}`}>
              <title>{d.tooltip ?? `${d.label}: ${d.value}${unit}`}</title>
              <rect
                x={x}
                y={y}
                width={barWidth}
                height={barH}
                rx={4}
                className={
                  d.value > 0
                    ? `${barColorClass} transition-all duration-300`
                    : 'fill-stone-200 dark:fill-stone-800'
                }
              />
              {d.value > 0 && (
                <text
                  x={x + barWidth / 2}
                  y={Math.max(11, y - 4)}
                  textAnchor="middle"
                  className="fill-stone-600 dark:fill-stone-300 text-[10px] font-medium"
                >
                  {d.value}
                  {unit}
                </text>
              )}
              <text
                x={x + barWidth / 2}
                y={height - 8}
                textAnchor="middle"
                className="fill-stone-500 dark:fill-stone-400 text-[10px]"
              >
                {d.label}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
