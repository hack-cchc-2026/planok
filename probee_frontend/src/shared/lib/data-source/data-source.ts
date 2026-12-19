import type {
  Dashboard,
  Evidence,
  EvidenceDraft,
  EvidenceFilters,
  EvidenceReviewRequest,
  ProjectCard,
  ProjectChanges,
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
}
