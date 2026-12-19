import type { WorkItem } from "@/types";

import type { WorkItemSort } from "./work-item-filters";

export function sortWorkItems(workItems: WorkItem[], sort: WorkItemSort): WorkItem[] {
  const directionFactor = sort.direction === "asc" ? 1 : -1;

  return [...workItems].sort((first, second) => {
    let comparison = 0;

    if (sort.field === "planned")
      comparison = first.plannedDate.localeCompare(second.plannedDate);
    else if (sort.field === "weight")
      comparison = first.weightPct - second.weightPct;
    else
      comparison = first.name.localeCompare(second.name, "es");

    if (comparison === 0)
      return first.id.localeCompare(second.id);

    return comparison * directionFactor;
  });
}
