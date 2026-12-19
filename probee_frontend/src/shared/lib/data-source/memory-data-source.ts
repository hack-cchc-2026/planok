import type {
  Dashboard,
  Evidence,
  EvidenceFilters,
  ProjectOverview,
  Report,
} from "@/types";

import type { DataSource } from "./data-source";
import { MEMORY_CREATE_EVIDENCE_MESSAGE, MEMORY_REVIEW_EVIDENCE_MESSAGE } from "./memory-messages";
import dashboardFixture from "./fixtures/dashboard.json";
import evidencesFixture from "./fixtures/evidences.json";
import projectOverviewFixture from "./fixtures/project-overview.json";
import reportFixture from "./fixtures/report.json";

export class MemoryDataSource implements DataSource {
  async getProjectOverview(): Promise<ProjectOverview> {
    return projectOverviewFixture as ProjectOverview;
  }

  async listEvidences(filters: EvidenceFilters = {}): Promise<Evidence[]> {
    const evidences = evidencesFixture as Evidence[];

    return evidences.filter((evidence) => {
      const matchesStatus = !filters.status || evidence.status === filters.status;
      const matchesWorkItem
        = !filters.workItemId || evidence.workItemId === filters.workItemId;

      return matchesStatus && matchesWorkItem;
    });
  }

  async getDashboard(): Promise<Dashboard> {
    return dashboardFixture as Dashboard;
  }

  async getReport(): Promise<Report> {
    return reportFixture as Report;
  }

  async createEvidence(): Promise<Evidence> {
    throw new Error(MEMORY_CREATE_EVIDENCE_MESSAGE);
  }

  async reviewEvidence(): Promise<Evidence> {
    throw new Error(MEMORY_REVIEW_EVIDENCE_MESSAGE);
  }
}
