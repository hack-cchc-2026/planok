import type { WorkItemStatus } from "@/types";

export const WORK_ITEM_STATUS_LABELS: Record<WorkItemStatus, string> = {
  cumplida: "Cumplida",
  observada: "Observada",
  en_revision: "En revisión",
  atrasada: "Atrasada",
  pendiente: "Pendiente",
};

export const WORK_ITEM_STATUS_CLASSES: Record<WorkItemStatus, string> = {
  cumplida: "bg-green-100 text-green-900",
  observada: "bg-amber-100 text-amber-900",
  en_revision: "bg-amber-100 text-amber-900",
  atrasada: "bg-red-100 text-red-900",
  pendiente: "bg-gray-100 text-gray-800",
};
