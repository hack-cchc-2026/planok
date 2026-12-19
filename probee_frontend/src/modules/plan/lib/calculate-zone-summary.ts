import type { WorkItem, WorkItemStatus } from "@/types";

export interface ZoneSummary {
  totalWeight: number;
  completedWeight: number;
  completionPct: number;
  counts: Record<WorkItemStatus, number>;
}

export function calculateZoneSummary(
  workItems: WorkItem[],
  statuses: Record<string, WorkItemStatus>,
): ZoneSummary {
  const counts: Record<WorkItemStatus, number> = {
    cumplida: 0,
    observada: 0,
    en_revision: 0,
    atrasada: 0,
    pendiente: 0,
  };

  let totalWeight = 0;
  let completedWeight = 0;

  for (const workItem of workItems) {
    const status = statuses[workItem.id] ?? "pendiente";

    counts[status] += 1;
    totalWeight += workItem.weightPct;

    if (status === "cumplida")
      completedWeight += workItem.weightPct;
  }

  const completionPct = totalWeight === 0
    ? 0
    : Math.round((completedWeight / totalWeight) * 100);

  return { totalWeight, completedWeight, completionPct, counts };
}
