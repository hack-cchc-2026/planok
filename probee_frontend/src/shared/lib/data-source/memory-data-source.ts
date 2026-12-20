import type {
  ArrangePlanResult,
  QualityCriteriaResult,
  CriteriaProposal,
  Dashboard,
  Evidence,
  EvidenceFilters,
  ImportProposal,
  OrganizationUser,
  PaymentStatement,
  PaymentStatementSummary,
  PlanSheet,
  ProjectCard,
  ProjectDocument,
  ProjectMember,
  ProjectOverview,
  ProjectSummary,
  GenerateCriteriaResult,
  Report,
  ReviewCriteriaResult,
  SheetLayer,
  WorkItem,
} from "@/types";

import type { DataSource } from "./data-source";
import {
  MEMORY_CREATE_EVIDENCE_MESSAGE,
  MEMORY_CRITERIA_MESSAGE,
  MEMORY_CREATE_PROJECT_MESSAGE,
  MEMORY_IMPORT_MESSAGE,
  MEMORY_MEMBERS_MESSAGE,
  MEMORY_PAYMENT_MESSAGE,
  MEMORY_PLAN_SHEET_MESSAGE,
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

  async arrangePlanAfterImport(): Promise<ArrangePlanResult> {
    throw new Error(MEMORY_IMPORT_MESSAGE);
  }

  /** El auditorio de ejemplo tiene su propio dibujo y no usa láminas. */
  async listSheets(): Promise<PlanSheet[]> {
    return [];
  }

  async createSheet(): Promise<PlanSheet> {
    throw new Error(MEMORY_PLAN_SHEET_MESSAGE);
  }

  async updateSheet(): Promise<PlanSheet> {
    throw new Error(MEMORY_PLAN_SHEET_MESSAGE);
  }

  async deleteSheet(): Promise<void> {
    throw new Error(MEMORY_PLAN_SHEET_MESSAGE);
  }

  async addSheetLayer(): Promise<SheetLayer> {
    throw new Error(MEMORY_PLAN_SHEET_MESSAGE);
  }

  async deleteSheetLayer(): Promise<void> {
    throw new Error(MEMORY_PLAN_SHEET_MESSAGE);
  }

  async replaceSheetZones(): Promise<PlanSheet> {
    throw new Error(MEMORY_PLAN_SHEET_MESSAGE);
  }

  async assignWorkItemZone(): Promise<WorkItem> {
    throw new Error(MEMORY_PLAN_SHEET_MESSAGE);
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

  async listPaymentStatements(): Promise<PaymentStatementSummary[]> {
    return [];
  }

  async getPaymentStatement(): Promise<PaymentStatement> {
    throw new Error(MEMORY_PAYMENT_MESSAGE);
  }

  async createPaymentStatement(): Promise<PaymentStatement> {
    throw new Error(MEMORY_PAYMENT_MESSAGE);
  }

  async recalculatePaymentStatement(): Promise<PaymentStatement> {
    throw new Error(MEMORY_PAYMENT_MESSAGE);
  }

  async updateDeclaredProgress(): Promise<PaymentStatement> {
    throw new Error(MEMORY_PAYMENT_MESSAGE);
  }

  async submitPaymentStatement(): Promise<PaymentStatement> {
    throw new Error(MEMORY_PAYMENT_MESSAGE);
  }

  async reviewPaymentStatement(): Promise<PaymentStatement> {
    throw new Error(MEMORY_PAYMENT_MESSAGE);
  }

  /** El auditorio de ejemplo no tiene especialidades: no hay criterios propuestos. */
  async listCriteriaProposals(): Promise<CriteriaProposal[]> {
    return [];
  }

  async generateCriteriaProposals(): Promise<GenerateCriteriaResult> {
    throw new Error(MEMORY_CRITERIA_MESSAGE);
  }

  async generateQualityCriteria(): Promise<QualityCriteriaResult> {
    throw new Error(MEMORY_CRITERIA_MESSAGE);
  }

  async acceptCriteriaProposals(): Promise<ReviewCriteriaResult> {
    throw new Error(MEMORY_CRITERIA_MESSAGE);
  }

  async discardCriteriaProposals(): Promise<ReviewCriteriaResult> {
    throw new Error(MEMORY_CRITERIA_MESSAGE);
  }

  async updateCriteriaProposal(): Promise<CriteriaProposal> {
    throw new Error(MEMORY_CRITERIA_MESSAGE);
  }

  async listOrganizationUsers(): Promise<OrganizationUser[]> {
    throw new Error(MEMORY_MEMBERS_MESSAGE);
  }

  async listProjectMembers(): Promise<ProjectMember[]> {
    throw new Error(MEMORY_MEMBERS_MESSAGE);
  }

  async saveProjectMember(): Promise<ProjectMember | null> {
    throw new Error(MEMORY_MEMBERS_MESSAGE);
  }

  async removeProjectMember(): Promise<void> {
    throw new Error(MEMORY_MEMBERS_MESSAGE);
  }
}
