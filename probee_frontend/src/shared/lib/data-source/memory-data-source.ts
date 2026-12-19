import type {
  Dashboard,
  Evidence,
  EvidenceFilters,
  ImportProposal,
  ProjectCard,
  ProjectDocument,
  ProjectOverview,
  ProjectSummary,
  Report,
} from "@/types";

import type { DataSource } from "./data-source";
import {
  MEMORY_CREATE_EVIDENCE_MESSAGE,
  MEMORY_CREATE_PROJECT_MESSAGE,
  MEMORY_IMPORT_MESSAGE,
  MEMORY_UPDATE_PROJECT_MESSAGE,
  MEMORY_REVIEW_EVIDENCE_MESSAGE,
} from "./memory-messages";
import dashboardFixture from "./fixtures/dashboard.json";
import evidencesFixture from "./fixtures/evidences.json";
import projectOverviewFixture from "./fixtures/project-overview.json";
import reportFixture from "./fixtures/report.json";

/** Datos de ejemplo de un solo proyecto (el auditorio). */
export class MemoryDataSource implements DataSource {
  async listProjects(): Promise<ProjectCard[]> {
    const overview = projectOverviewFixture as ProjectOverview;
    const dashboard = dashboardFixture as Dashboard;
    const { id, name, status, cutoffDate } = overview.project;

    return [{
      id,
      name,
      status,
      cutoffDate,
      address: null,
      startDate: null,
      endDate: null,
      today: overview.today,
      workItemCount: overview.workItems.length,
      actualProgress: dashboard.actualProgress,
      plannedProgress: dashboard.plannedProgress,
    }];
  }

  async createProject(): Promise<ProjectSummary> {
    throw new Error(MEMORY_CREATE_PROJECT_MESSAGE);
  }

  async updateProject(): Promise<ProjectSummary> {
    throw new Error(MEMORY_UPDATE_PROJECT_MESSAGE);
  }

  async uploadProjectDocuments(): Promise<ProjectDocument[]> {
    throw new Error(MEMORY_IMPORT_MESSAGE);
  }

  async getImportProposal(): Promise<ImportProposal> {
    throw new Error(MEMORY_IMPORT_MESSAGE);
  }

  async applyImport(): Promise<ProjectSummary> {
    throw new Error(MEMORY_IMPORT_MESSAGE);
  }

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
