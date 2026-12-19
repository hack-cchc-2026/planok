import type { LateWorkItem } from "@/types";

export function filterLateWorkItems(
  lateWorkItems: LateWorkItem[],
  zoneId: string | null,
): LateWorkItem[] {
  if (!zoneId)
    return lateWorkItems;

  return lateWorkItems.filter((lateWorkItem) => lateWorkItem.zoneId === zoneId);
}
