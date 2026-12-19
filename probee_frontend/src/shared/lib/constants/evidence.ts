import type { EvidenceStatus, Result } from "@/types";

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
