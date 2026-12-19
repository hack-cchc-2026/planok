import type {
  Dashboard,
  Evidence,
  EvidenceFilters,
  ProjectOverview,
} from "@/types";
import { requestJson } from "../api";
import type { DataSource } from "./data-source";

const API_BASE_PATH = "/api";

export class HttpDataSource implements DataSource {
  private readonly getToken: () => string | null;
  private readonly onUnauthorized: () => void;

  constructor(getToken: () => string | null, onUnauthorized: () => void) {
    this.getToken = getToken;
    this.onUnauthorized = onUnauthorized;
  }

  private get<T>(path: string): Promise<T> {
    return requestJson<T>(`${API_BASE_PATH}${path}`, {
      token: this.getToken(),
      onUnauthorized: this.onUnauthorized,
    });
  }

  getProjectOverview(): Promise<ProjectOverview> {
    return this.get("/projects/current");
  }

  listEvidences(filters: EvidenceFilters = {}): Promise<Evidence[]> {
    const searchParams = new URLSearchParams();
    if (filters.status)
      searchParams.set("status", filters.status);
    if (filters.workItemId)
      searchParams.set("workItemId", filters.workItemId);

    const queryString = searchParams.toString();
    return this.get(queryString ? `/evidences?${queryString}` : "/evidences");
  }

  getDashboard(): Promise<Dashboard> {
    return this.get("/dashboard");
  }
}
