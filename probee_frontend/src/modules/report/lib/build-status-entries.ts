import type { WorkItemStatus } from "@/types";

const STATUS_ORDER: WorkItemStatus[] = [
  "cumplida",
  "en_revision",
  "observada",
  "atrasada",
  "pendiente",
];

export interface StatusEntry {
  status: WorkItemStatus;
  count: number;
}

export function buildStatusEntries(statusCounts: Record<WorkItemStatus, number>): StatusEntry[] {
  return STATUS_ORDER.map((status) => ({ status, count: statusCounts[status] ?? 0 }));
}
