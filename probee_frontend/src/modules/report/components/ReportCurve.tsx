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
      className="md:col-span-2"
      title="Curva de avance"
      description="Plan contra avance real, por fecha."
      action={(
        <ul className="flex shrink-0 flex-col gap-1 text-base text-content print:text-[11px] md:text-sm">
          <li className="flex items-center gap-2">
            <span aria-hidden className="h-0 w-5 border-t-2 border-dashed border-slate-400" />
            Plan
          </li>
          <li className="flex items-center gap-2">
            <span aria-hidden className="h-1 w-5 rounded-full bg-brand-500" />
            Real
          </li>
        </ul>
      )}
    >
      <div className="flex flex-col gap-1">
        <div className="flex gap-2">
          <div
            aria-hidden
            className="tabular flex h-56 flex-col justify-between text-right text-base text-content-muted print:h-28 print:text-[11px] md:text-sm"
          >
            {[...CURVE_GRID_LEVELS].reverse().map((level) => (
              <span key={level} className="leading-none">{`${level} %`}</span>
            ))}
          </div>
          <div
            role="img"
            aria-label={describeCurve(curve, today)}
            className="relative h-56 min-w-0 flex-1 print:h-28"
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
                  strokeOpacity={0.07}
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
                  stroke="#94a3b8"
                  strokeDasharray="3 4"
                  strokeWidth={1.25}
                  vectorEffect="non-scaling-stroke"
                />
              )}
              <defs>
                <linearGradient id="report-actual-area" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#f26b1d" stopOpacity={0.22} />
                  <stop offset="100%" stopColor="#f26b1d" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <path d={geometry.actualAreaPath} fill="url(#report-actual-area)" stroke="none" />
              <path
                d={geometry.plannedPath}
                fill="none"
                stroke="#94a3b8"
                strokeDasharray="6 5"
                strokeWidth={2}
                vectorEffect="non-scaling-stroke"
              />
              <path
                d={geometry.actualPath}
                fill="none"
                stroke="#f26b1d"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2.5}
                vectorEffect="non-scaling-stroke"
              />
            </svg>
            {geometry.todayPosition !== null && (
              <span
                aria-hidden
                className="absolute top-0 -translate-x-full pr-1 text-base font-medium text-content-muted print:text-[11px] md:text-sm"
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
