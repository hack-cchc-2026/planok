"use client";

import {
  Area,
  CartesianGrid,
  ComposedChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { formatShortDate } from "@/shared/lib/format";
import { Card, CardHeader } from "@/shared/ui";
import type { CurvePoint } from "@/types";

import { buildCurveSeries } from "../lib";
import { CurveTooltip } from "./CurveTooltip";

interface ProgressCurveChartProps {
  curve: CurvePoint[];
  today: string;
}

const AXIS_TICK = { fontSize: 13, fill: "#5a6985" };
const PERCENT_TICKS = [0, 25, 50, 75, 100];

export function ProgressCurveChart({ curve, today }: ProgressCurveChartProps) {
  const series = buildCurveSeries(curve, today);

  return (
    <Card className="flex flex-col">
      <CardHeader
        title="Avance acumulado"
        description="Plan contra avance real, por fecha."
        action={(
          <ul className="flex shrink-0 flex-col gap-1 text-sm text-content sm:flex-row sm:gap-4">
            <li className="flex items-center gap-2">
              <span aria-hidden className="h-0 w-5 border-t-2 border-dashed border-slate-500" />
              Plan
            </li>
            <li className="flex items-center gap-2">
              <span aria-hidden className="h-1 w-5 rounded-full bg-brand-600" />
              Real
            </li>
          </ul>
        )}
      />

      <div className="h-72 px-2 pb-4 pt-3 md:h-80 md:px-4">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={series} margin={{ top: 12, right: 16, bottom: 0, left: -8 }}>
            <defs>
              <linearGradient id="actual-fill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#ea580c" stopOpacity={0.28} />
                <stop offset="100%" stopColor="#ea580c" stopOpacity={0.02} />
              </linearGradient>
            </defs>

            <CartesianGrid vertical={false} stroke="#0f172a" strokeOpacity={0.08} />

            <XAxis
              dataKey="day"
              tickFormatter={formatShortDate}
              tick={AXIS_TICK}
              tickLine={false}
              axisLine={false}
              minTickGap={24}
            />
            <YAxis
              domain={[0, 100]}
              ticks={PERCENT_TICKS}
              tickFormatter={(value: number) => `${value}%`}
              tick={AXIS_TICK}
              tickLine={false}
              axisLine={false}
              width={48}
            />

            <Tooltip content={<CurveTooltip />} cursor={{ stroke: "#94a3b8", strokeDasharray: "3 4" }} />

            <ReferenceLine
              x={today}
              stroke="#0f172a"
              strokeDasharray="4 4"
              label={{ value: "Hoy", position: "insideTopRight", fill: "#0f172a", fontSize: 13, fontWeight: 600 }}
            />

            <Area
              type="monotone"
              dataKey="planned"
              stroke="#64748b"
              strokeWidth={2}
              strokeDasharray="6 5"
              fill="none"
              dot={false}
              activeDot={{ r: 4 }}
              isAnimationActive={false}
            />
            <Area
              type="monotone"
              dataKey="actual"
              stroke="#ea580c"
              strokeWidth={3}
              fill="url(#actual-fill)"
              dot={{ r: 3, fill: "#fff", stroke: "#ea580c", strokeWidth: 2 }}
              activeDot={{ r: 5 }}
              connectNulls={false}
              isAnimationActive={false}
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}
