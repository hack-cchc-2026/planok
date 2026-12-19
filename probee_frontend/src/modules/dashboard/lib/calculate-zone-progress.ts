import type { WorkItem, WorkItemStatus, Zone } from "@/types";

export interface ZoneProgress {
  zoneId: string;
  name: string;
  plannedPct: number;
  actualPct: number;
  lateCount: number;
}

function toPercentage(part: number, total: number): number {
  return total === 0 ? 0 : Math.round((part / total) * 100);
}

export function calculateZoneProgress(
  zones: Zone[],
  workItems: WorkItem[],
  statuses: Record<string, WorkItemStatus>,
  today: string,
): ZoneProgress[] {
  return zones.map((zone) => {
    const zoneItems = workItems.filter((workItem) => workItem.zoneId === zone.id);
    const totalWeight = zoneItems.reduce((sum, workItem) => sum + workItem.weightPct, 0);

    const plannedWeight = zoneItems
      .filter((workItem) => workItem.plannedDate <= today)
      .reduce((sum, workItem) => sum + workItem.weightPct, 0);

    const actualWeight = zoneItems
      .filter((workItem) => statuses[workItem.id] === "cumplida")
      .reduce((sum, workItem) => sum + workItem.weightPct, 0);

    return {
      zoneId: zone.id,
      name: zone.name,
      plannedPct: toPercentage(plannedWeight, totalWeight),
      actualPct: toPercentage(actualWeight, totalWeight),
      lateCount: zoneItems.filter((workItem) => statuses[workItem.id] === "atrasada").length,
    };
  });
}
