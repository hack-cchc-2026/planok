import { CheckCircle2 } from "lucide-react";

import { formatShortDate } from "@/shared/lib/format";
import { EmptyState } from "@/shared/ui";
import type { LateWorkItem, ReportZone } from "@/types";

import { formatDaysLate } from "../lib";
import { ReportSection } from "./ReportSection";

interface ReportLateItemsProps {
  lateWorkItems: LateWorkItem[];
  zones: ReportZone[];
}

export function ReportLateItems({ lateWorkItems, zones }: ReportLateItemsProps) {
  return (
    <ReportSection title="Partidas atrasadas" description="Ordenadas por días de atraso.">
      {lateWorkItems.length === 0
        ? (
            <EmptyState icon={CheckCircle2} title="Nada atrasado" message="No hay partidas atrasadas a la fecha." />
          )
        : (
            <ul className="flex flex-col gap-2 print:gap-1">
              {lateWorkItems.map((lateWorkItem) => {
                const zoneName = zones.find((zone) => zone.zoneId === lateWorkItem.zoneId)?.name ?? "";

                return (
                  <li
                    key={lateWorkItem.workItemId}
                    className="flex items-start justify-between gap-3 rounded-xl border border-red-200/70 bg-red-50/60 p-3 print:p-2"
                  >
                    <div className="flex min-w-0 flex-col gap-0.5">
                      <p className="text-base font-semibold text-content-strong print:text-xs md:text-sm">
                        {lateWorkItem.name}
                      </p>
                      <p className="text-base text-content-muted print:text-[11px] md:text-sm">
                        {`${zoneName} · plan ${formatShortDate(lateWorkItem.plannedDate)}`}
                      </p>
                    </div>
                    <p className="tabular shrink-0 text-base font-semibold text-red-700 print:text-xs md:text-sm">
                      {formatDaysLate(lateWorkItem.daysLate)}
                    </p>
                  </li>
                );
              })}
            </ul>
          )}
    </ReportSection>
  );
}
