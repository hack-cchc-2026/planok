import { formatShortDate } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";
import type { CurvePoint } from "@/types";

import { buildCurveGeometry, CURVE_GRID_LEVELS, describeCurve } from "../lib";
import { ReportSection } from "./ReportSection";

interface ReportCurveProps {
  curve: CurvePoint[];
  today: string;
}

const TICK_ALIGN_CLASSES = {
  start: "translate-x-0",
  center: "-translate-x-1/2",
  end: "-translate-x-full",
} as const;

export function ReportCurve({ curve, today }: ReportCurveProps) {
  const geometry = buildCurveGeometry(curve, today);

  return (
    <ReportSection
      title="Curva de avance"
      description="Plan contra avance real, por fecha."
      action={(
        <ul className="flex shrink-0 flex-col gap-1 text-base text-content print:text-[11px] md:text-sm">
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
    >
      <div className="flex flex-col gap-1">
        <div className="flex gap-2">
          <div
            aria-hidden
            className="tabular flex h-44 flex-col justify-between text-right text-base text-content-muted print:h-28 print:text-[11px] md:text-sm"
          >
            {[...CURVE_GRID_LEVELS].reverse().map((level) => (
              <span key={level} className="leading-none">{`${level} %`}</span>
            ))}
          </div>
          <div
            role="img"
            aria-label={describeCurve(curve, today)}
            className="relative h-44 min-w-0 flex-1 print:h-28"
          >
            <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="absolute inset-0 h-full w-full overflow-visible">
              {CURVE_GRID_LEVELS.map((level) => (
                <line
                  key={level}
                  x1={0}
                  x2={100}
                  y1={100 - level}
                  y2={100 - level}
                  stroke="#0f172a"
                  strokeOpacity={0.12}
                  strokeWidth={1}
                  vectorEffect="non-scaling-stroke"
                />
              ))}
              {geometry.todayPosition !== null && (
                <line
                  x1={geometry.todayPosition}
                  x2={geometry.todayPosition}
                  y1={0}
                  y2={100}
                  stroke="#1e3a8a"
                  strokeDasharray="4 4"
                  strokeWidth={1.5}
                  vectorEffect="non-scaling-stroke"
                />
              )}
              <path
                d={geometry.plannedPath}
                fill="none"
                stroke="#64748b"
                strokeDasharray="6 5"
                strokeWidth={2}
                vectorEffect="non-scaling-stroke"
              />
              <path
                d={geometry.actualPath}
                fill="none"
                stroke="#2563eb"
                strokeLinejoin="round"
                strokeWidth={3}
                vectorEffect="non-scaling-stroke"
              />
            </svg>
            {geometry.todayPosition !== null && (
              <span
                aria-hidden
                className="absolute top-0 -translate-x-full pr-1 text-base font-semibold text-brand-800 print:text-[11px] md:text-sm"
                style={{ left: `${geometry.todayPosition}%` }}
              >
                Hoy
              </span>
            )}
          </div>
        </div>
        <div aria-hidden className="relative ml-12 h-6 print:ml-10 print:h-4">
          {geometry.ticks.map((tick) => (
            <span
              key={tick.day}
              className={cn(
                "absolute whitespace-nowrap text-base text-content-muted print:text-[11px] md:text-sm",
                TICK_ALIGN_CLASSES[tick.align],
              )}
              style={{ left: `${tick.position}%` }}
            >
              {formatShortDate(tick.day)}
            </span>
          ))}
        </div>
      </div>
    </ReportSection>
  );
}
