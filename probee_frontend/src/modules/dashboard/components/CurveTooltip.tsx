import { formatShortDate } from "@/shared/lib/format";

import type { CurveSeriesPoint } from "../lib";

interface CurveTooltipProps {
  active?: boolean;
  payload?: Array<{ payload: CurveSeriesPoint }>;
}

export function CurveTooltip({ active, payload }: CurveTooltipProps) {
  const point = payload?.[0]?.payload;

  if (!active || !point)
    return null;

  return (
    <div className="flex flex-col gap-1.5 rounded-xl border border-line/10 bg-surface px-3.5 py-2.5 text-sm shadow-raised">
      <p className="font-semibold text-content-strong">{formatShortDate(point.day)}</p>
      <p className="tabular text-content">{`Plan: ${point.planned} %`}</p>

      {point.actual !== null && (
        <p className="tabular font-medium text-brand-700">{`Real: ${point.actual} %`}</p>
      )}
    </div>
  );
}
