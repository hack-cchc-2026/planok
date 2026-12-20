import { WORK_ITEM_STATUS_LABELS } from "@/shared/lib/constants";
import { formatDecimal } from "@/shared/lib/format";
import { StatusChip } from "@/shared/ui";
import type { Report } from "@/types";

import { buildStatusEntries, STATUS_CHART_COLORS } from "../lib";
import { ReportSection } from "./ReportSection";

interface ReportStatusCountsProps {
  statusCounts: Report["statusCounts"];
}

export function ReportStatusCounts({ statusCounts }: ReportStatusCountsProps) {
  const entries = buildStatusEntries(statusCounts);
  const total = entries.reduce((sum, entry) => sum + entry.count, 0);
  const visibleEntries = entries.filter((entry) => entry.count > 0);

  return (
    <ReportSection className="md:col-span-2" title="Partidas por estado">
      <ul className="grid grid-cols-1 gap-2 min-[420px]:grid-cols-2 print:grid-cols-5 print:gap-1.5 md:grid-cols-3 xl:grid-cols-5">
        {entries.map((entry) => (
          <li
            key={entry.status}
            className="flex items-center justify-between gap-2 rounded-xl bg-canvas px-3 py-2 print:flex-col print:items-start print:px-2 print:py-1.5 md:flex-col md:items-start"
          >
            <StatusChip status={entry.status} />
            <span className="tabular text-2xl font-semibold text-content-strong print:text-lg">{entry.count}</span>
          </li>
        ))}
      </ul>
      {total > 0 && (
        <div className="mt-auto flex flex-col gap-3 border-t border-line/[0.08] pt-4 print:hidden">
          <p className="text-base font-medium text-content-strong md:text-sm">{`Distribución de las ${total} partidas`}</p>
          <div
            role="img"
            aria-label={visibleEntries
              .map((entry) => `${WORK_ITEM_STATUS_LABELS[entry.status]} ${entry.count}`)
              .join(", ")}
            className="flex h-4 w-full gap-0.5 overflow-hidden rounded-full bg-slate-100"
          >
            {visibleEntries.map((entry) => (
              <span
                key={entry.status}
                className="h-full first:rounded-l-full last:rounded-r-full"
                style={{ width: `${(entry.count / total) * 100}%`, backgroundColor: STATUS_CHART_COLORS[entry.status] }}
              />
            ))}
          </div>
          <ul className="flex flex-wrap gap-x-5 gap-y-2">
            {visibleEntries.map((entry) => (
              <li key={entry.status} className="flex items-center gap-2 text-base text-content md:text-sm">
                <span aria-hidden className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: STATUS_CHART_COLORS[entry.status] }} />
                {WORK_ITEM_STATUS_LABELS[entry.status]}
                <span className="tabular font-semibold text-content-strong">
                  {`${formatDecimal(Math.round((entry.count / total) * 1000) / 10)} %`}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </ReportSection>
  );
}
