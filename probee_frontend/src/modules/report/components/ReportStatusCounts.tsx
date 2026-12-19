import { StatusChip } from "@/shared/ui";
import type { Report } from "@/types";

import { buildStatusEntries } from "../lib";
import { ReportSection } from "./ReportSection";

interface ReportStatusCountsProps {
  statusCounts: Report["statusCounts"];
}

export function ReportStatusCounts({ statusCounts }: ReportStatusCountsProps) {
  return (
    <ReportSection title="Partidas por estado">
      <ul className="grid grid-cols-1 gap-2 min-[420px]:grid-cols-2 print:grid-cols-5 print:gap-1.5 md:grid-cols-5">
        {buildStatusEntries(statusCounts).map((entry) => (
          <li
            key={entry.status}
            className="flex items-center justify-between gap-2 rounded-xl bg-canvas px-3 py-2 print:flex-col print:items-start print:px-2 print:py-1.5 md:flex-col md:items-start"
          >
            <StatusChip status={entry.status} />
            <span className="tabular text-2xl font-semibold text-content-strong print:text-lg">{entry.count}</span>
          </li>
        ))}
      </ul>
    </ReportSection>
  );
}
