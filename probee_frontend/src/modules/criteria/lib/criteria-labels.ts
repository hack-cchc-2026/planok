import type { CriteriaMethod, CriteriaProposalStatus, CriterionDiscipline } from "@/types";

export const DISCIPLINE_LABELS: Record<CriterionDiscipline, string> = {
  electrica: "Eléctrica",
  sanitaria: "Sanitaria",
  estructura: "Estructura",
  arquitectura: "Arquitectura",
  otra: "Otra",
};

export const STATUS_LABELS: Record<CriteriaProposalStatus, string> = {
  propuesto: "Propuesto",
  aceptado: "Aceptado",
  descartado: "Descartado",
};

export const METHOD_LABELS: Record<CriteriaMethod, string> = {
  reglas: "Reglas",
  modelo: "Modelo",
};

/** Código del plano o documento de origen: "ELE-01 · EL-TABL" → "ELE-01". */
export function sourceCode(sourceRef: string): string {
  return sourceRef.split(" · ")[0]?.trim() || sourceRef;
}
