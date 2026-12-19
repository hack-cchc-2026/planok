import type {
  ApplyImportRequest,
  Dashboard,
  Evidence,
  EvidenceDraft,
  EvidenceFilters,
  EvidenceReviewRequest,
  ImportProposal,
  LayerDraft,
  PaymentStatement,
  PaymentStatementReview,
  PaymentStatementSummary,
  PlanSheet,
  ProjectCard,
  ProjectChanges,
  ProjectDocument,
  ProjectDocumentUpload,
  ProjectDraft,
  ProjectOverview,
  ProjectSummary,
  Report,
  SheetChanges,
  SheetDraft,
  SheetLayer,
  SheetZoneInput,
  WorkItem,
} from "@/types";

/** Lecturas y escrituras del proyecto elegido; listProjects entrega todos los de la organización. */
export interface DataSource {
  listProjects: () => Promise<ProjectCard[]>;
  createProject: (draft: ProjectDraft) => Promise<ProjectSummary>;
  updateProject: (projectId: string, changes: ProjectChanges) => Promise<ProjectSummary>;
  getProjectOverview: () => Promise<ProjectOverview>;
  listEvidences: (filters?: EvidenceFilters) => Promise<Evidence[]>;
  getDashboard: () => Promise<Dashboard>;
  getReport: () => Promise<Report>;
  createEvidence: (draft: EvidenceDraft) => Promise<Evidence>;
  reviewEvidence: (request: EvidenceReviewRequest) => Promise<Evidence>;
  /** Carga de documentos de un proyecto en borrador (no tiene que ser el elegido). */
  uploadProjectDocuments: (projectId: string, uploads: ProjectDocumentUpload[]) => Promise<ProjectDocument[]>;
  getImportProposal: (projectId: string) => Promise<ImportProposal>;
  applyImport: (projectId: string, request: ApplyImportRequest) => Promise<ProjectSummary>;
  /** Láminas del proyecto elegido, con sus capas y recintos. */
  listSheets: () => Promise<PlanSheet[]>;
  createSheet: (draft: SheetDraft) => Promise<PlanSheet>;
  updateSheet: (sheetId: string, changes: SheetChanges) => Promise<PlanSheet>;
  deleteSheet: (sheetId: string) => Promise<void>;
  addSheetLayer: (draft: LayerDraft) => Promise<SheetLayer>;
  deleteSheetLayer: (sheetId: string, layerId: string) => Promise<void>;
  /** Reemplaza los recintos de la lámina: los que no vienen se borran. */
  replaceSheetZones: (sheetId: string, zones: SheetZoneInput[]) => Promise<PlanSheet>;
  /** Ubica una partida en un recinto, o la deja sin recinto con null. */
  assignWorkItemZone: (workItemId: string, zoneId: string | null) => Promise<WorkItem>;
  /** Estados de pago del proyecto elegido, del más reciente al más antiguo. */
  listPaymentStatements: () => Promise<PaymentStatementSummary[]>;
  getPaymentStatement: (statementId: string) => Promise<PaymentStatement>;
  /** Prepara el siguiente estado de pago; sin fecha de corte usa la fecha de trabajo del proyecto. */
  createPaymentStatement: (cutoffDate: string | null) => Promise<PaymentStatement>;
  recalculatePaymentStatement: (statementId: string) => Promise<PaymentStatement>;
  submitPaymentStatement: (statementId: string) => Promise<PaymentStatement>;
  reviewPaymentStatement: (statementId: string, review: PaymentStatementReview) => Promise<PaymentStatement>;
  deletePaymentStatement: (statementId: string) => Promise<void>;
}
