import { formatShortDate } from "@/shared/lib/format";
import type { CurvePoint } from "@/types";

import { buildCurveChart, type ChartSize } from "../lib";

const CHART_SIZE: ChartSize = {
  width: 300,
  height: 220,
  paddingLeft: 44,
  paddingRight: 12,
  paddingTop: 12,
  paddingBottom: 34,
};

const GRID_LEVELS = [0, 50, 100];
const AXIS_FONT_SIZE = 14;

interface ProgressCurveChartProps {
  curve: CurvePoint[];
  today: string;
}

export function ProgressCurveChart({ curve, today }: ProgressCurveChartProps) {
  const chart = buildCurveChart(curve, today, CHART_SIZE);

  if (!chart)
    return null;

  const plotHeight = CHART_SIZE.height - CHART_SIZE.paddingTop - CHART_SIZE.paddingBottom;
  const bottomY = CHART_SIZE.paddingTop + plotHeight;

  return (
    <figure className="flex flex-col gap-3">
      <svg
        viewBox={`0 0 ${CHART_SIZE.width} ${CHART_SIZE.height}`}
        role="img"
        aria-label="Avance acumulado: plan contra real"
        className="w-full"
      >
        {GRID_LEVELS.map((level) => {
          const gridY = CHART_SIZE.paddingTop + plotHeight - (level / 100) * plotHeight;

          return (
            <g key={level}>
              <line
                x1={CHART_SIZE.paddingLeft}
                x2={CHART_SIZE.width - CHART_SIZE.paddingRight}
                y1={gridY}
                y2={gridY}
                stroke="#d1d5db"
                strokeWidth={1}
              />
              <text
                x={CHART_SIZE.paddingLeft - 6}
                y={gridY + 5}
                textAnchor="end"
                fontSize={AXIS_FONT_SIZE}
                fill="#374151"
              >
                {`${level}%`}
              </text>
            </g>
          );
        })}

        {chart.todayX !== null && (
          <line
            x1={chart.todayX}
            x2={chart.todayX}
            y1={CHART_SIZE.paddingTop}
            y2={bottomY}
            stroke="#9ca3af"
            strokeWidth={1}
            strokeDasharray="2 3"
          />
        )}

        <path d={chart.plannedPath} fill="none" stroke="#374151" strokeWidth={2} strokeDasharray="6 4" />
        <path d={chart.actualPath} fill="none" stroke="#1d4ed8" strokeWidth={3} />

        <text x={CHART_SIZE.paddingLeft} y={CHART_SIZE.height - 8} fontSize={AXIS_FONT_SIZE} fill="#374151">
          {formatShortDate(chart.firstDay)}
        </text>
        <text
          x={CHART_SIZE.width - CHART_SIZE.paddingRight}
          y={CHART_SIZE.height - 8}
          textAnchor="end"
          fontSize={AXIS_FONT_SIZE}
          fill="#374151"
        >
          {formatShortDate(chart.lastDay)}
        </text>
      </svg>

      <figcaption className="flex flex-wrap gap-x-6 gap-y-1 text-base text-gray-800">
        <span>Línea punteada: plan</span>
        <span>Línea azul: real</span>
      </figcaption>
    </figure>
  );
}
