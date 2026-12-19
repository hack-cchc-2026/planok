import type {
  Dashboard,
  Evidence,
  EvidenceFilters,
  ProjectOverview,
} from "@/types";

export interface DataSource {
  getProjectOverview: () => Promise<ProjectOverview>;
  listEvidences: (filters?: EvidenceFilters) => Promise<Evidence[]>;
  getDashboard: () => Promise<Dashboard>;
}
