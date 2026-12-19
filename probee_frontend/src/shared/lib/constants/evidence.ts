import type { EvidenceStatus, Result } from "@/types";

import type { StatusTone } from "./work-item-status";

export const EVIDENCE_STATUS_LABELS: Record<EvidenceStatus, string> = {
  pendiente: "Por revisar",
  verificada: "Verificada",
  rechazada: "Rechazada",
};

export const RESULT_LABELS: Record<Result, string> = {
  cumple: "Cumple",
  observado: "Observado",
  no_ejecutado: "No ejecutado",
};

export const EVIDENCE_STATUS_TONES: Record<EvidenceStatus, StatusTone> = {
  pendiente: "warning",
  verificada: "success",
  rechazada: "danger",
};
