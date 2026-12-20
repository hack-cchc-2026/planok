import type { WorkItemStatus } from "@/types";

export const STATUS_CHART_COLORS: Record<WorkItemStatus, string> = {
  cumplida: "#4ade80",
  en_revision: "#fbbf24",
  observada: "#fde047",
  atrasada: "#f87171",
  pendiente: "#cbd5e1",
};
