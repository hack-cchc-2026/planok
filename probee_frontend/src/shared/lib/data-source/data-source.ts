import type {
  Dashboard,
  Evidence,
  EvidenceDraft,
  EvidenceFilters,
  ProjectOverview,
} from "@/types";

export interface DataSource {
  getProjectOverview: () => Promise<ProjectOverview>;
  listEvidences: (filters?: EvidenceFilters) => Promise<Evidence[]>;
  getDashboard: () => Promise<Dashboard>;
  createEvidence: (draft: EvidenceDraft) => Promise<Evidence>;
}
