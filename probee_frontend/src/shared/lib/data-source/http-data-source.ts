import type {
  Dashboard,
  Evidence,
  EvidenceDraft,
  EvidenceFilters,
  EvidenceReviewRequest,
  ProjectOverview,
  Report,
} from "@/types";

import { requestJson, type RequestOptions } from "../api";
import { buildEvidenceFormData } from "./build-evidence-form-data";
import { notifyDataChanged } from "./data-change-event";
import type { DataSource } from "./data-source";

const API_BASE_PATH = "/api";

export class HttpDataSource implements DataSource {
  private readonly getToken: () => string | null;
  private readonly onUnauthorized: () => void;

  constructor(getToken: () => string | null, onUnauthorized: () => void) {
    this.getToken = getToken;
    this.onUnauthorized = onUnauthorized;
  }

  private request<T>(path: string, options: Omit<RequestOptions, "token" | "onUnauthorized"> = {}): Promise<T> {
    return requestJson<T>(path, { ...options, token: this.getToken(), onUnauthorized: this.onUnauthorized });
  }

  getProjectOverview(): Promise<ProjectOverview> {
    return this.request(`${API_BASE_PATH}/projects/current`);
  }

  listEvidences(filters: EvidenceFilters = {}): Promise<Evidence[]> {
    const searchParams = new URLSearchParams();

    if (filters.status)
      searchParams.set("status", filters.status);

    if (filters.workItemId)
      searchParams.set("workItemId", filters.workItemId);

    const queryString = searchParams.toString();
    const path = queryString
      ? `${API_BASE_PATH}/evidences?${queryString}`
      : `${API_BASE_PATH}/evidences`;

    return this.request(path);
  }

  getDashboard(): Promise<Dashboard> {
    return this.request(`${API_BASE_PATH}/dashboard`);
  }

  getReport(): Promise<Report> {
    return this.request(`${API_BASE_PATH}/report`);
  }

  async createEvidence(draft: EvidenceDraft): Promise<Evidence> {
    const evidence = await this.request<Evidence>(`${API_BASE_PATH}/evidences`, {
      method: "POST",
      body: buildEvidenceFormData(draft),
    });

    notifyDataChanged();

    return evidence;
  }

  async reviewEvidence(request: EvidenceReviewRequest): Promise<Evidence> {
    const evidence = await this.request<Evidence>(
      `${API_BASE_PATH}/evidences/${encodeURIComponent(request.evidenceId)}`,
      {
        method: "PATCH",
        json: { status: request.status, rejectionReason: request.rejectionReason },
      },
    );

    notifyDataChanged();

    return evidence;
  }
}
