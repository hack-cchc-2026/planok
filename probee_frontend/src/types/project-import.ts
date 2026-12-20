/** Tipos de la carga de documentos de un proyecto en borrador: ficha, presupuesto y Gantt. */

export type ProjectDocumentType = "presupuesto" | "gantt" | "ficha" | "plano" | "especialidad" | "otro";

export type WorkItemKind = "pago" | "control";

export interface ProjectDocument {
  fileId: string;
  filename: string;
  docType: ProjectDocumentType;
}

/** Un archivo por subir; sin tipo, el servidor lo reconoce por su contenido y su nombre. */
export interface ProjectDocumentUpload {
  file: File;
  docType: ProjectDocumentType | null;
}

export interface ImportProject {
  name: string | null;
  address: string | null;
  startDate: string | null;
  endDate: string | null;
  cutoffDate: string | null;
  ownerName: string | null;
  contractorName: string | null;
  contractMode: string | null;
  retentionPct: number | null;
  currency: string | null;
  ufValue: number | null;
  vatPct: number | null;
  overheadPct: number | null;
  profitPct: number | null;
  contractAmount: number | null;
}

export interface ImportWorkItem {
  id: string;
  name: string;
  edtCode: string | null;
  chapter: string | null;
  /** Piso: negativo en subterráneos; null cuando la partida es de todo el proyecto. */
  level: number | null;
  plannedStart: string | null;
  plannedDate: string;
  /** Peso en centésimas de punto: 10.000 es el 100 % de la obra. */
  weightBp: number;
  kind: WorkItemKind;
  /** Avance que declara la constructora a la fecha de corte (0 a 100). */
  declaredPct: number | null;
  plannedPct: number | null;
  source: string | null;
  /** Transcrita por el asistente desde un PDF: hay que revisarla antes de aplicar. */
  readByModel?: boolean;
  /** Página del PDF de donde salió. */
  page?: number | null;
}

export interface ImportBudgetChapter {
  code: string;
  name: string;
  /** Vacío para quien no ve el presupuesto (sin el permiso «Presupuesto y pagos: ver»). */
  directCost: number | null;
  paymentItemCount: number;
  source: string;
  readByModel?: boolean;
  page?: number | null;
}

export interface ImportBudget {
  sheetName: string;
  /** Vacío para quien no ve el presupuesto (sin el permiso «Presupuesto y pagos: ver»). */
  directCost: number | null;
  itemCount: number;
  /** Presupuesto en PDF transcrito por el asistente. */
  readByModel?: boolean;
  chapters: ImportBudgetChapter[];
}

export interface ImportWarning {
  origin: string;
  message: string;
}

export interface ImportProposal {
  project: ImportProject;
  /** Archivo, hoja y fila de donde salió cada dato del proyecto. */
  sources: Record<string, string>;
  /** Campos del proyecto que leyó el asistente: la ficha y lo que venga de un PDF. */
  modelFields?: string[];
  budget: ImportBudget | null;
  workItems: ImportWorkItem[];
  warnings: ImportWarning[];
  documents: ProjectDocument[];
  weightSumBp: number;
  paymentItemCount: number;
  controlItemCount: number;
}

/** Qué se hizo con el plano y las partidas al guardar la importación. */
export interface ArrangePlanResult {
  sheetId: string | null;
  zones: number;
  layers: number;
  workItems: number;
  assigned: number;
  assignedByModel: number;
  unassigned: number;
  workItemsWithNewCriteria: number;
  usedModel: boolean;
  warnings: string[];
}

export interface ApplyImportRequest {
  project: ImportProject;
  workItems: ImportWorkItem[];
}

export interface ProjectContract {
  ownerName: string | null;
  contractorName: string | null;
  contractMode: string | null;
  retentionPct: number | null;
  currency: string | null;
  ufValue: number | null;
  vatPct: number | null;
  overheadPct: number | null;
  profitPct: number | null;
}
