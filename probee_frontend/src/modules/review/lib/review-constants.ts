import type { EvidenceStatus } from "@/types";

export const REJECTION_REASON_MAX_LENGTH = 200;

export const REJECTION_REASON_REQUIRED_MESSAGE = "Escribe el motivo del rechazo para continuar.";

export const DEFAULT_REVIEW_STATUS: EvidenceStatus = "pendiente";

export type ReviewSort = "flagged_first" | "oldest" | "newest";

export const DEFAULT_REVIEW_SORT: ReviewSort = "flagged_first";

export const REVIEW_SORT_OPTIONS: ReadonlyArray<{ value: ReviewSort; label: string }> = [
  { value: "flagged_first", label: "Advertencias primero" },
  { value: "oldest", label: "Más antiguas primero" },
  { value: "newest", label: "Más recientes primero" },
];

export const REVIEW_STATUS_OPTIONS: ReadonlyArray<{ value: EvidenceStatus; label: string }> = [
  { value: "pendiente", label: "Por revisar" },
  { value: "verificada", label: "Verificada" },
  { value: "rechazada", label: "Rechazada" },
];

export interface ReviewFilters {
  query: string;
  zoneId: string | null;
  status: EvidenceStatus;
}
