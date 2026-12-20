import type {
  ActivityEntry,
  CreatePlatformAdminInput,
  CreateTenantInput,
  CreateTenantUserInput,
  ListTenantLlmModelsInput,
  McpInfo,
  ModuleCatalogItem,
  Permissions,
  PlatformAdmin,
  PlatformAdminProfile,
  PlatformIntegrations,
  Tenant,
  TenantLlmModels,
  TenantLlmSettings,
  TenantLlmTestResult,
  TenantProject,
  TenantUser,
  UpdateTenantInput,
  UpdateTenantLlmInput,
  UpdateTenantUserInput,
} from "@/types/platform";
import { requestJson, type RequestOptions } from "./request-json";

// El route handler /api/* reenvía solo hacia /api/v1/platform/* del backend.
const API_BASE_PATH = "/api";

interface LoginResponse {
  accessToken: string;
  expiresIn: number;
  admin: PlatformAdminProfile;
}

export function loginPlatformAdmin(email: string, password: string): Promise<LoginResponse> {
  return requestJson(`${API_BASE_PATH}/auth/login`, {
    method: "POST",
    body: { email: email.trim(), password },
  });
}

export class PlatformApi {
  private readonly token: string;
  private readonly onUnauthorized: () => void;

  constructor(token: string, onUnauthorized: () => void) {
    this.token = token;
    this.onUnauthorized = onUnauthorized;
  }

  private request<T>(path: string, options: Omit<RequestOptions, "token" | "onUnauthorized"> = {}): Promise<T> {
    return requestJson<T>(`${API_BASE_PATH}${path}`, {
      ...options,
      token: this.token,
      onUnauthorized: this.onUnauthorized,
    });
  }

  listModules(): Promise<ModuleCatalogItem[]> {
    return this.request("/modules");
  }

  listTenants(): Promise<Tenant[]> {
    return this.request("/tenants");
  }

  getTenant(tenantId: string): Promise<Tenant> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}`);
  }

  createTenant(input: CreateTenantInput): Promise<Tenant> {
    return this.request("/tenants", { method: "POST", body: input });
  }

  updateTenant(tenantId: string, input: UpdateTenantInput): Promise<Tenant> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}`, { method: "PATCH", body: input });
  }

  loadDemoData(tenantId: string): Promise<void> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/demo-data`, { method: "POST" });
  }

  listTenantUsers(tenantId: string): Promise<TenantUser[]> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/users`);
  }

  createTenantUser(tenantId: string, input: CreateTenantUserInput): Promise<TenantUser> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/users`, { method: "POST", body: input });
  }

  updateTenantUser(tenantId: string, userId: string, input: UpdateTenantUserInput): Promise<TenantUser> {
    return this.request(
      `/tenants/${encodeURIComponent(tenantId)}/users/${encodeURIComponent(userId)}`,
      { method: "PATCH", body: input },
    );
  }

  replaceTenantUserPermissions(tenantId: string, userId: string, permissions: Permissions): Promise<TenantUser> {
    return this.request(
      `/tenants/${encodeURIComponent(tenantId)}/users/${encodeURIComponent(userId)}/permissions`,
      { method: "PUT", body: { permissions } },
    );
  }

  listTenantProjects(tenantId: string): Promise<TenantProject[]> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/projects`);
  }

  getIntegrations(): Promise<PlatformIntegrations> {
    return this.request("/integrations");
  }

  getTenantMcp(tenantId: string): Promise<McpInfo> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/mcp`);
  }

  listTenantActivity(tenantId: string, filters: { userId?: string; channel?: string; before?: number } = {}): Promise<ActivityEntry[]> {
    const params = new URLSearchParams({ limit: "50" });
    if (filters.userId)
      params.set("userId", filters.userId);
    if (filters.channel)
      params.set("channel", filters.channel);
    if (filters.before)
      params.set("before", String(filters.before));
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/activity?${params.toString()}`);
  }

  getTenantLlm(tenantId: string): Promise<TenantLlmSettings> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/llm`);
  }

  updateTenantLlm(tenantId: string, input: UpdateTenantLlmInput): Promise<TenantLlmSettings> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/llm`, { method: "PUT", body: input });
  }

  listTenantLlmModels(tenantId: string, input: ListTenantLlmModelsInput): Promise<TenantLlmModels> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/llm/models`, { method: "POST", body: input });
  }

  testTenantLlm(tenantId: string): Promise<TenantLlmTestResult> {
    return this.request(`/tenants/${encodeURIComponent(tenantId)}/llm/test`, { method: "POST" });
  }

  listAdmins(): Promise<PlatformAdmin[]> {
    return this.request("/admins");
  }

  createAdmin(input: CreatePlatformAdminInput): Promise<PlatformAdmin> {
    return this.request("/admins", { method: "POST", body: input });
  }

  updateAdmin(adminId: string, input: { isActive?: boolean; name?: string; password?: string }): Promise<PlatformAdmin> {
    return this.request(`/admins/${encodeURIComponent(adminId)}`, { method: "PATCH", body: input });
  }
}
