import type { WorkItemStatus } from "@/types";

export const STATUS_CHART_ORDER: readonly WorkItemStatus[] = [
  "cumplida",
  "en_revision",
  "observada",
  "atrasada",
  "pendiente",
];

export const STATUS_CHART_COLORS: Record<WorkItemStatus, string> = {
  cumplida: "#16a34a",
  en_revision: "#d97706",
  observada: "#facc15",
  atrasada: "#dc2626",
  pendiente: "#64748b",
};

export interface StatusCount {
  status: WorkItemStatus;
  count: number;
}

export function countWorkItemStatuses(statuses: Record<string, WorkItemStatus>): StatusCount[] {
  const statusValues = Object.values(statuses);

  return STATUS_CHART_ORDER
    .map((status) => ({
      status,
      count: statusValues.filter((value) => value === status).length,
    }))
    .filter((entry) => entry.count > 0);
}
