import type { WorkItem, WorkItemStatus } from "@/types";

import type { WorkItemFilters } from "./work-item-filters";

function normalize(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036F]/g, "").toLowerCase();
}

export function filterWorkItems(
  workItems: WorkItem[],
  statuses: Record<string, WorkItemStatus>,
  filters: WorkItemFilters,
): WorkItem[] {
  const normalizedQuery = normalize(filters.query.trim());

  return workItems.filter((workItem) => {
    const status = statuses[workItem.id] ?? "pendiente";

    const matchesQuery = !normalizedQuery
      || normalize(`${workItem.id} ${workItem.name}`).includes(normalizedQuery);
    const matchesZone = !filters.zoneId || workItem.zoneId === filters.zoneId;
    const matchesStatus = !filters.status || status === filters.status;

    return matchesQuery && matchesZone && matchesStatus;
  });
}
