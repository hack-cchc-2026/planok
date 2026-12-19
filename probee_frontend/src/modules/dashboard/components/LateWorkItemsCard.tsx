import { CheckCircle2 } from "lucide-react";

import { formatShortDate } from "@/shared/lib/format";
import { Card, CardHeader, EmptyState } from "@/shared/ui";
import type { LateWorkItem, Zone } from "@/types";

import { ZoneFilter } from "./ZoneFilter";

interface LateWorkItemsCardProps {
  lateWorkItems: LateWorkItem[];
  zones: Zone[];
  selectedZoneId: string | null;
  onZoneChange: (zoneId: string | null) => void;
}

const MAX_BAR_DAYS = 7;

export function LateWorkItemsCard({
  lateWorkItems,
  zones,
  selectedZoneId,
  onZoneChange,
}: LateWorkItemsCardProps) {
  return (
    <Card className="flex flex-col">
      <CardHeader title="Partidas atrasadas" description="Ordenadas por días de atraso." />

      <div className="px-5 pt-3">
        <ZoneFilter zones={zones} selectedZoneId={selectedZoneId} onChange={onZoneChange} />
      </div>

      {lateWorkItems.length === 0
        ? (
            <EmptyState
              icon={CheckCircle2}
              title="Nada atrasado"
              message="No hay partidas atrasadas en este recinto."
            />
          )
        : (
            <ul className="flex flex-col gap-3 p-5">
              {lateWorkItems.map((lateWorkItem) => {
                const zoneName = zones.find((zone) => zone.id === lateWorkItem.zoneId)?.name;
                const dayLabel = lateWorkItem.daysLate === 1 ? "día" : "días";
                const barWidth = Math.min(lateWorkItem.daysLate / MAX_BAR_DAYS, 1) * 100;

                return (
                  <li key={lateWorkItem.workItemId} className="flex flex-col gap-2 rounded-xl border border-red-200/70 bg-red-50/60 p-3.5">
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex min-w-0 flex-col gap-0.5">
                        <p className="text-sm font-semibold text-content-strong">
                          {lateWorkItem.name}
                        </p>
                        <p className="text-sm text-content-muted">
                          {`${zoneName ?? ""} · plan ${formatShortDate(lateWorkItem.plannedDate)}`}
                        </p>
                      </div>

                      <p className="tabular shrink-0 text-sm font-semibold text-red-700">
                        {`${lateWorkItem.daysLate} ${dayLabel}`}
                      </p>
                    </div>

                    <div aria-hidden className="h-1.5 w-full rounded-full bg-red-100">
                      <div className="h-full rounded-full bg-red-600" style={{ width: `${barWidth}%` }} />
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
    </Card>
  );
}
