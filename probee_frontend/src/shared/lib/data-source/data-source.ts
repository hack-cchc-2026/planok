import type {
  ApplyImportRequest,
  Dashboard,
  Evidence,
  EvidenceDraft,
  EvidenceFilters,
  EvidenceReviewRequest,
  ImportProposal,
  ProjectCard,
  ProjectChanges,
  ProjectDocument,
  ProjectDocumentUpload,
  ProjectDraft,
  ProjectOverview,
  ProjectSummary,
  Report,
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
}
