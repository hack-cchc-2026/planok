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

import { requestJson, type RequestOptions } from "../api";
import { buildEvidenceFormData } from "./build-evidence-form-data";
import { notifyDataChanged } from "./data-change-event";
import type { DataSource } from "./data-source";
import { NO_PROJECT_SELECTED_MESSAGE } from "./project-messages";

const API_BASE_PATH = "/api";

export class HttpDataSource implements DataSource {
  private readonly getToken: () => string | null;
  private readonly onUnauthorized: () => void;
  private readonly getProjectId: () => string | null;

  constructor(
    getToken: () => string | null,
    onUnauthorized: () => void,
    getProjectId: () => string | null = () => null,
  ) {
    this.getToken = getToken;
    this.onUnauthorized = onUnauthorized;
    this.getProjectId = getProjectId;
  }

  private request<T>(path: string, options: Omit<RequestOptions, "token" | "onUnauthorized"> = {}): Promise<T> {
    return requestJson<T>(path, { ...options, token: this.getToken(), onUnauthorized: this.onUnauthorized });
  }

  private projectPath(suffix = ""): string {
    const projectId = this.getProjectId();

    if (!projectId)
      throw new Error(NO_PROJECT_SELECTED_MESSAGE);

    return `${API_BASE_PATH}/projects/${encodeURIComponent(projectId)}${suffix}`;
  }

  listProjects(): Promise<ProjectCard[]> {
    return this.request(`${API_BASE_PATH}/projects`);
  }

  async createProject(draft: ProjectDraft): Promise<ProjectSummary> {
    const project = await this.request<ProjectSummary>(`${API_BASE_PATH}/projects`, {
      method: "POST",
      json: draft,
    });

    notifyDataChanged();

    return project;
  }

  async updateProject(projectId: string, changes: ProjectChanges): Promise<ProjectSummary> {
    const project = await this.request<ProjectSummary>(
      `${API_BASE_PATH}/projects/${encodeURIComponent(projectId)}`,
      { method: "PATCH", json: changes },
    );

    notifyDataChanged();

    return project;
  }

  async uploadProjectDocuments(projectId: string, uploads: ProjectDocumentUpload[]): Promise<ProjectDocument[]> {
    const body = new FormData();

    for (const upload of uploads) {
      body.append("files", upload.file, upload.file.name);
      body.append("docTypes", upload.docType ?? "");
    }

    return this.request(`${API_BASE_PATH}/projects/${encodeURIComponent(projectId)}/imports`, { method: "POST", body });
  }

  getImportProposal(projectId: string): Promise<ImportProposal> {
    return this.request(`${API_BASE_PATH}/projects/${encodeURIComponent(projectId)}/imports/proposal`);
  }

  async applyImport(projectId: string, request: ApplyImportRequest): Promise<ProjectSummary> {
    const project = await this.request<ProjectSummary>(
      `${API_BASE_PATH}/projects/${encodeURIComponent(projectId)}/imports/apply`,
      { method: "POST", json: request },
    );

    notifyDataChanged();

    return project;
  }

  async arrangePlanAfterImport(projectId: string): Promise<ArrangePlanResult> {
    const result = await this.request<ArrangePlanResult>(
      `${API_BASE_PATH}/projects/${encodeURIComponent(projectId)}/imports/arrange-plan`,
      { method: "POST" },
    );

    notifyDataChanged();

    return result;
  }

  listSheets(): Promise<PlanSheet[]> {
    return this.request(this.projectPath("/sheets"));
  }

  async createSheet(draft: SheetDraft): Promise<PlanSheet> {
    const body = new FormData();

    body.append("file", draft.file, draft.file.name);
    body.append("name", draft.name);
    body.append("code", draft.code);
    body.append("levels", draft.levels.join(","));

    if (draft.page)
      body.append("page", String(draft.page));

    return this.changed(this.request<PlanSheet>(this.projectPath("/sheets"), { method: "POST", body }));
  }

  updateSheet(sheetId: string, changes: SheetChanges): Promise<PlanSheet> {
    return this.changed(this.request<PlanSheet>(this.sheetPath(sheetId), { method: "PATCH", json: changes }));
  }

  deleteSheet(sheetId: string): Promise<void> {
    return this.changed(this.request<void>(this.sheetPath(sheetId), { method: "DELETE" }));
  }

  addSheetLayer(draft: LayerDraft): Promise<SheetLayer> {
    const body = new FormData();

    body.append("file", draft.file, draft.file.name);
    body.append("name", draft.name);
    body.append("discipline", draft.discipline);

    if (draft.page)
      body.append("page", String(draft.page));

    return this.changed(this.request<SheetLayer>(this.sheetPath(draft.sheetId, "/layers"), { method: "POST", body }));
  }

  deleteSheetLayer(sheetId: string, layerId: string): Promise<void> {
    return this.changed(
      this.request<void>(this.sheetPath(sheetId, `/layers/${encodeURIComponent(layerId)}`), { method: "DELETE" }),
    );
  }

  replaceSheetZones(sheetId: string, zones: SheetZoneInput[]): Promise<PlanSheet> {
    return this.changed(this.request<PlanSheet>(this.sheetPath(sheetId, "/zones"), { method: "PUT", json: { zones } }));
  }

  assignWorkItemZone(workItemId: string, zoneId: string | null): Promise<WorkItem> {
    return this.changed(
      this.request<WorkItem>(this.projectPath(`/work-items/${encodeURIComponent(workItemId)}/zone`), {
        method: "PATCH",
        json: { zoneId },
      }),
    );
  }

  listPaymentStatements(): Promise<PaymentStatementSummary[]> {
    return this.request(this.projectPath("/payment-statements"));
  }

  getPaymentStatement(number: number): Promise<PaymentStatement> {
    return this.request(this.statementPath(number));
  }

  createPaymentStatement(cutoffDate: string | null): Promise<PaymentStatement> {
    return this.changed(
      this.request<PaymentStatement>(this.projectPath("/payment-statements"), { method: "POST", json: { cutoffDate } }),
    );
  }

  recalculatePaymentStatement(number: number): Promise<PaymentStatement> {
    return this.changed(this.request<PaymentStatement>(this.statementPath(number, "/recalculate"), { method: "POST" }));
  }

  updateDeclaredProgress(number: number, workItemId: string, declaredPct: number): Promise<PaymentStatement> {
    return this.changed(
      this.request<PaymentStatement>(this.statementPath(number, `/lines/${encodeURIComponent(workItemId)}`), {
        method: "PATCH",
        json: { declaredPct },
      }),
    );
  }

  submitPaymentStatement(number: number): Promise<PaymentStatement> {
    return this.changed(this.request<PaymentStatement>(this.statementPath(number, "/submit"), { method: "POST" }));
  }

  reviewPaymentStatement(number: number, review: PaymentStatementReview): Promise<PaymentStatement> {
    const request =
      review.decision === "aprobar"
        ? this.request<PaymentStatement>(this.statementPath(number, "/approve"), { method: "POST" })
        : this.request<PaymentStatement>(this.statementPath(number, "/observe"), {
            method: "POST",
            json: { comment: review.comment },
          });
    return this.changed(request);
  }

  listCriteriaProposals(filters: CriteriaFilters = {}): Promise<CriteriaProposal[]> {
    const searchParams = new URLSearchParams();

    if (filters.level !== undefined && filters.level !== null)
      searchParams.set("level", String(filters.level));
    if (filters.discipline)
      searchParams.set("discipline", filters.discipline);
    if (filters.status)
      searchParams.set("status", filters.status);

    const query = searchParams.toString();

    return this.request(this.projectPath(`/criteria-proposals${query ? `?${query}` : ""}`));
  }

  generateCriteriaProposals(request: GenerateCriteriaRequest): Promise<GenerateCriteriaResult> {
    return this.changed(
      this.request<GenerateCriteriaResult>(this.projectPath("/criteria-proposals"), {
        method: "POST",
        json: { sheetId: request.sheetId ?? null, useModel: request.useModel ?? true },
      }),
    );
  }

  generateQualityCriteria(): Promise<QualityCriteriaResult> {
    return this.changed(this.request<QualityCriteriaResult>(this.projectPath("/quality-criteria"), { method: "POST" }));
  }

  acceptCriteriaProposals(ids: string[]): Promise<ReviewCriteriaResult> {
    return this.changed(
      this.request<ReviewCriteriaResult>(this.projectPath("/criteria-proposals/accept"), { method: "POST", json: { ids } }),
    );
  }

  discardCriteriaProposals(ids: string[]): Promise<ReviewCriteriaResult> {
    return this.changed(
      this.request<ReviewCriteriaResult>(this.projectPath("/criteria-proposals/discard"), { method: "POST", json: { ids } }),
    );
  }

  updateCriteriaProposal(id: string, text: string): Promise<CriteriaProposal> {
    return this.changed(
      this.request<CriteriaProposal>(this.projectPath(`/criteria-proposals/${encodeURIComponent(id)}`), {
        method: "PATCH",
        json: { text },
      }),
    );
  }

  private statementPath(number: number, suffix = ""): string {
    return this.projectPath(`/payment-statements/${number}${suffix}`);
  }

  private sheetPath(sheetId: string, suffix = ""): string {
    return this.projectPath(`/sheets/${encodeURIComponent(sheetId)}${suffix}`);
  }

  /** Avisa a las pantallas que recarguen solo si el cambio se guardó. */
  private async changed<T>(request: Promise<T>): Promise<T> {
    const result = await request;

    notifyDataChanged();

    return result;
  }

  async getProjectOverview(): Promise<ProjectOverview> {
    return this.request(this.projectPath());
  }

  async listEvidences(filters: EvidenceFilters = {}): Promise<Evidence[]> {
    const searchParams = new URLSearchParams();

    if (filters.status)
      searchParams.set("status", filters.status);

    if (filters.workItemId)
      searchParams.set("workItemId", filters.workItemId);

    const queryString = searchParams.toString();
    const path = this.projectPath("/evidences");

    return this.request(queryString ? `${path}?${queryString}` : path);
  }

  async getDashboard(): Promise<Dashboard> {
    return this.request(this.projectPath("/dashboard"));
  }

  async getReport(): Promise<Report> {
    return this.request(this.projectPath("/report"));
  }

  async createEvidence(draft: EvidenceDraft): Promise<Evidence> {
    const evidence = await this.request<Evidence>(this.projectPath("/evidences"), {
      method: "POST",
      body: buildEvidenceFormData(draft),
    });

    notifyDataChanged();

    return evidence;
  }

  async reviewEvidence(request: EvidenceReviewRequest): Promise<Evidence> {
    const evidence = await this.request<Evidence>(
      this.projectPath(`/evidences/${encodeURIComponent(request.evidenceId)}`),
      {
        method: "PATCH",
        json: { status: request.status, rejectionReason: request.rejectionReason, progressPct: request.progressPct ?? undefined, result: request.result },
      },
    );

    notifyDataChanged();

    return evidence;
  }

  listOrganizationUsers(): Promise<OrganizationUser[]> {
    return this.request(`${API_BASE_PATH}/users`);
  }

  listProjectMembers(projectId: string): Promise<ProjectMember[]> {
    return this.request(`${API_BASE_PATH}/projects/${encodeURIComponent(projectId)}/members`);
  }

  saveProjectMember(projectId: string, userId: string, permissions: Permissions): Promise<ProjectMember | null> {
    return this.request(
      `${API_BASE_PATH}/users/${encodeURIComponent(userId)}/projects/${encodeURIComponent(projectId)}/permissions`,
      { method: "PUT", json: { permissions } },
    );
  }

  async removeProjectMember(projectId: string, userId: string): Promise<void> {
    await this.request<void>(
      `${API_BASE_PATH}/projects/${encodeURIComponent(projectId)}/members/${encodeURIComponent(userId)}`,
      { method: "DELETE" },
    );
  }
}
