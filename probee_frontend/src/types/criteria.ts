/** Criterios de revisión propuestos desde las especialidades, para partidas que ya existen. */

export type CriterionDiscipline = "electrica" | "sanitaria" | "estructura" | "arquitectura" | "otra";
export type CriteriaProposalStatus = "propuesto" | "aceptado" | "descartado";
export type CriteriaMethod = "reglas" | "modelo";
export type CriteriaSourceKind = "capa" | "documento" | "memoria";

export interface CriteriaProposal {
  id: string;
  workItemId: string;
  workItemName: string;
  edtCode: string | null;
  level: number | null;
  sheetId: string | null;
  text: string;
  discipline: CriterionDiscipline;
  sourceKind: CriteriaSourceKind;
  /** De dónde salió: "ELE-01 · EL-TABL", "ELE-02" o "Ficha · memoria eléctrica". */
  sourceRef: string;
  method: CriteriaMethod;
  status: CriteriaProposalStatus;
  createdAt: string;
  createdBy: string;
  reviewedAt: string | null;
  reviewedBy: string | null;
}

export interface CriteriaFilters {
  level?: number | null;
  discipline?: CriterionDiscipline | null;
  status?: CriteriaProposalStatus | null;
}

export interface GenerateCriteriaRequest {
  /** Sin lámina: todo el proyecto. */
  sheetId?: string | null;
  useModel?: boolean;
}

/** Criterios de calidad que redactó el asistente para partidas sin criterios (se aceptan de una vez). */
export interface QualityCriteriaResult {
  workItemsWithNewCriteria: number;
  usedModel: boolean;
  warnings: string[];
}

export interface GenerateCriteriaResult {
  created: number;
  byRules: number;
  byModel: number;
  /** Ya estaban en la partida, ya se habían propuesto o se repetían. */
  repeated: number;
  usedModel: boolean;
  warnings: string[];
  proposals: CriteriaProposal[];
}

export interface ReviewCriteriaResult {
  proposals: CriteriaProposal[];
  /** No se podían aceptar o descartar en su estado. */
  skipped: number;
}
