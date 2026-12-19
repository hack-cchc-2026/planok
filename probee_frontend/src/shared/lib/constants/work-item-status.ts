import type { WorkItemStatus, WorkItemStatusNote } from "@/types";

export type StatusTone = "success" | "warning" | "danger" | "neutral";

export const WORK_ITEM_STATUS_LABELS: Record<WorkItemStatus, string> = {
  cumplida: "Cumplida",
  observada: "Observada",
  en_revision: "En revisión",
  atrasada: "Atrasada",
  pendiente: "Pendiente",
};

export const WORK_ITEM_STATUS_NOTE_LABELS: Record<WorkItemStatusNote, string> = {
  observada: "observada",
  en_revision: "en revisión",
};

export const NO_STATUS_NOTES: readonly WorkItemStatusNote[] = [];

export function describeWorkItemStatus(
  status: WorkItemStatus,
  notes: readonly WorkItemStatusNote[] = NO_STATUS_NOTES,
): string {
  return [
    WORK_ITEM_STATUS_LABELS[status],
    ...notes.map((note) => WORK_ITEM_STATUS_NOTE_LABELS[note]),
  ].join(" · ");
}

export const WORK_ITEM_STATUS_TONES: Record<WorkItemStatus, StatusTone> = {
  cumplida: "success",
  observada: "warning",
  en_revision: "warning",
  atrasada: "danger",
  pendiente: "neutral",
};

export const STATUS_TONE_HEX: Record<StatusTone, string> = {
  success: "#16a34a",
  warning: "#d97706",
  danger: "#dc2626",
  neutral: "#64748b",
};
