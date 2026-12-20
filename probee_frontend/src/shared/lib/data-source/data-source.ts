import type {
  ApplyImportRequest,
  ArrangePlanResult,
  CriteriaFilters,
  CriteriaProposal,
  Dashboard,
  Evidence,
  EvidenceDraft,
  EvidenceFilters,
  EvidenceReviewRequest,
  GenerateCriteriaRequest,
  GenerateCriteriaResult,
  QualityCriteriaResult,
  ImportProposal,
  LayerDraft,
  OrganizationUser,
  PaymentStatement,
  PaymentStatementReview,
  PaymentStatementSummary,
  Permissions,
  PlanSheet,
  ProjectCard,
  ProjectChanges,
  ProjectDocument,
  ProjectDocumentUpload,
  ProjectDraft,
  ProjectMember,
  ProjectOverview,
  ProjectSummary,
  Report,
  ReviewCriteriaResult,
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
  /** Con las partidas guardadas: arma la lámina con el plano cargado, ubica las partidas y redacta criterios. */
  arrangePlanAfterImport: (projectId: string) => Promise<ArrangePlanResult>;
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
  /** Un estado de pago por su número correlativo en el proyecto. */
  getPaymentStatement: (number: number) => Promise<PaymentStatement>;
  /** Prepara el siguiente estado de pago; sin fecha de corte usa la fecha de trabajo del proyecto. */
  createPaymentStatement: (cutoffDate: string | null) => Promise<PaymentStatement>;
  recalculatePaymentStatement: (number: number) => Promise<PaymentStatement>;
  /** Cambia el avance declarado (0 a 100) de una partida en el borrador. */
  updateDeclaredProgress: (number: number, workItemId: string, declaredPct: number) => Promise<PaymentStatement>;
  submitPaymentStatement: (number: number) => Promise<PaymentStatement>;
  reviewPaymentStatement: (number: number, review: PaymentStatementReview) => Promise<PaymentStatement>;
  /** Criterios de revisión propuestos desde las especialidades, por piso y partida. */
  listCriteriaProposals: (filters?: CriteriaFilters) => Promise<CriteriaProposal[]>;
  /** Propone criterios desde una lámina, o desde todo el proyecto sin sheetId. */
  generateCriteriaProposals: (request: GenerateCriteriaRequest) => Promise<GenerateCriteriaResult>;
  /** El asistente redacta criterios de calidad para las partidas sin criterios; no necesita planos. */
  generateQualityCriteria: () => Promise<QualityCriteriaResult>;
  acceptCriteriaProposals: (ids: string[]) => Promise<ReviewCriteriaResult>;
  discardCriteriaProposals: (ids: string[]) => Promise<ReviewCriteriaResult>;
  updateCriteriaProposal: (id: string, text: string) => Promise<CriteriaProposal>;
  /** Personas de la organización (necesita usuarios:ver). */
  listOrganizationUsers: () => Promise<OrganizationUser[]>;
  /** Personas de un proyecto, con su empresa y permisos (no tiene que ser el elegido). */
  listProjectMembers: (projectId: string) => Promise<ProjectMember[]>;
  /** Agrega a la persona al proyecto o cambia sus permisos ahí; sin permisos, la quita. */
  saveProjectMember: (projectId: string, userId: string, permissions: Permissions) => Promise<ProjectMember | null>;
  removeProjectMember: (projectId: string, userId: string) => Promise<void>;
}
