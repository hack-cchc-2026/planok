import type {
  Dashboard,
  Evidence,
  EvidenceDraft,
  EvidenceFilters,
  EvidenceReviewRequest,
  ProjectOverview,
  Report,
} from "@/types";

export interface DataSource {
  getProjectOverview: () => Promise<ProjectOverview>;
  listEvidences: (filters?: EvidenceFilters) => Promise<Evidence[]>;
  getDashboard: () => Promise<Dashboard>;
  getReport: () => Promise<Report>;
  createEvidence: (draft: EvidenceDraft) => Promise<Evidence>;
  reviewEvidence: (request: EvidenceReviewRequest) => Promise<Evidence>;
}
