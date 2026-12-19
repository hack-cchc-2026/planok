export type ModuleKey =
  | "plan"
  | "evidence"
  | "review"
  | "dashboard"
  | "report"
  | "users"
  | "assistant"
  | "mcp";

export type PermissionAction = "read" | "write" | "approve";

export type Permissions = Partial<Record<ModuleKey, PermissionAction[]>>;

export interface ModuleAction {
  action: PermissionAction;
  label: string;
}

export interface ModuleCatalogItem {
  module: ModuleKey;
  label: string;
  description: string;
  actions: ModuleAction[];
}

export interface PlatformAdminProfile {
  id: string;
  name: string;
  email: string;
}

export interface PlatformSession {
  accessToken: string;
  expiresAt: number;
  admin: PlatformAdminProfile;
}

export interface Tenant {
  id: string;
  slug: string;
  name: string;
  isActive: boolean;
  enabledModules: ModuleKey[];
  createdAt: string;
  userCount: number;
}

export interface CreateTenantInput {
  slug: string;
  name: string;
  enabledModules: ModuleKey[];
  loadDemoData: boolean;
}

export interface UpdateTenantInput {
  name?: string;
  isActive?: boolean;
  enabledModules?: ModuleKey[];
}

export interface TenantUser {
  id: string;
  name: string;
  email: string;
  isActive: boolean;
  createdAt: string;
  permissions: Permissions;
}

export interface CreateTenantUserInput {
  name: string;
  email: string;
  password: string;
  permissions: Permissions;
}

export interface UpdateTenantUserInput {
  name?: string;
  isActive?: boolean;
  password?: string;
}

export interface PlatformAdmin {
  id: string;
  name: string;
  email: string;
  isActive: boolean;
  createdAt: string;
}

export interface CreatePlatformAdminInput {
  name: string;
  email: string;
  password: string;
}
