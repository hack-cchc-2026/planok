import type {
  Actor,
  Dashboard,
  Evidence,
  EvidenceDraft,
  EvidenceFilters,
  EvidenceReviewRequest,
  ProjectOverview,
  Report,
} from "@/types";

import { requestJson } from "../api";
import { buildEvidenceFormData } from "./build-evidence-form-data";
import { notifyDataChanged } from "./data-change-event";
import type { DataSource } from "./data-source";

const API_BASE_PATH = "/api";

export class HttpDataSource implements DataSource {
  private readonly getActor: () => Actor | null;

  constructor(getActor: () => Actor | null) {
    this.getActor = getActor;
  }

  getProjectOverview(): Promise<ProjectOverview> {
    return requestJson(`${API_BASE_PATH}/projects/current`, this.getActor());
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

    return requestJson(path, this.getActor());
  }

  getDashboard(): Promise<Dashboard> {
    return requestJson(`${API_BASE_PATH}/dashboard`, this.getActor());
  }

  getReport(): Promise<Report> {
    return requestJson(`${API_BASE_PATH}/report`, this.getActor());
  }

  async createEvidence(draft: EvidenceDraft): Promise<Evidence> {
    const evidence = await requestJson<Evidence>(
      `${API_BASE_PATH}/evidences`,
      this.getActor(),
      { method: "POST", body: buildEvidenceFormData(draft) },
    );

    notifyDataChanged();

    return evidence;
  }

  async reviewEvidence(request: EvidenceReviewRequest): Promise<Evidence> {
    const evidence = await requestJson<Evidence>(
      `${API_BASE_PATH}/evidences/${encodeURIComponent(request.evidenceId)}`,
      this.getActor(),
      {
        method: "PATCH",
        json: { status: request.status, rejectionReason: request.rejectionReason },
      },
    );

    notifyDataChanged();

    return evidence;
  }
}
