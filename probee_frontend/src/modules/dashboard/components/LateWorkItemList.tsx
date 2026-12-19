import { EmptyState } from "@/shared/ui";
import type { LateWorkItem, Zone } from "@/types";

interface LateWorkItemListProps {
  lateWorkItems: LateWorkItem[];
  zones: Zone[];
}

export function LateWorkItemList({ lateWorkItems, zones }: LateWorkItemListProps) {
  if (lateWorkItems.length === 0)
    return <EmptyState message="No hay partidas atrasadas." />;

  return (
    <ul className="flex flex-col gap-3">
      {lateWorkItems.map((lateWorkItem) => {
        const zoneName = zones.find((zone) => zone.id === lateWorkItem.zoneId)?.name;
        const dayLabel = lateWorkItem.daysLate === 1 ? "día" : "días";

        return (
          <li
            key={lateWorkItem.workItemId}
            className="flex flex-col gap-1 rounded-lg border border-red-200 bg-red-50 p-4"
          >
            <p className="text-base font-medium text-gray-900">{lateWorkItem.name}</p>
            <p className="text-base text-gray-800">
              {`${zoneName ?? ""} · ${lateWorkItem.daysLate} ${dayLabel} de atraso`}
            </p>
          </li>
        );
      })}
    </ul>
  );
}
