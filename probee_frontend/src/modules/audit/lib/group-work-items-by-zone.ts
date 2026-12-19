import type { WorkItem, Zone } from "@/types";

export interface WorkItemGroup {
  zone: Zone;
  workItems: WorkItem[];
}

function normalize(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036F]/g, "").toLowerCase();
}

export function groupWorkItemsByZone(
  zones: Zone[],
  workItems: WorkItem[],
  query: string,
): WorkItemGroup[] {
  const normalizedQuery = normalize(query.trim());

  return zones
    .map((zone) => ({
      zone,
      workItems: workItems.filter(
        (workItem) =>
          workItem.zoneId === zone.id
          && (!normalizedQuery
            || normalize(`${workItem.id} ${workItem.name}`).includes(normalizedQuery)),
      ),
    }))
    .filter((group) => group.workItems.length > 0);
}
