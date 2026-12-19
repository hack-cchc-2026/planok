import { formatShortDate } from "@/shared/lib/format";
import { StatusChip } from "@/shared/ui";
import type { WorkItem, WorkItemStatus, Zone } from "@/types";

interface ZoneWorkItemListProps {
  zone: Zone;
  workItems: WorkItem[];
  statuses: Record<string, WorkItemStatus>;
}

export function ZoneWorkItemList({ zone, workItems, statuses }: ZoneWorkItemListProps) {
  return (
    <section aria-labelledby="zone-title" className="flex flex-col gap-3">
      <h2 id="zone-title" className="text-xl font-semibold text-gray-900">
        {zone.name}
      </h2>

      <ul className="flex flex-col gap-3">
        {workItems.map((workItem) => (
          <li
            key={workItem.id}
            className="flex flex-col gap-2 rounded-lg border border-gray-200 p-4"
          >
            <div className="flex items-start justify-between gap-3">
              <p className="text-base font-medium text-gray-900">{workItem.name}</p>
              <StatusChip status={statuses[workItem.id] ?? "pendiente"} />
            </div>

            <p className="text-base text-gray-700">
              {`Plan: ${formatShortDate(workItem.plannedDate)} · Peso: ${workItem.weightPct} %`}
            </p>
          </li>
        ))}
      </ul>
    </section>
  );
}
