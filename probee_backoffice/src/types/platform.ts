export type ModuleKey =
  | "plan"
  | "evidence"
  | "review"
  | "dashboard"
  | "report"
  | "budget"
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
  assistantInstructions: string;
  mcpUrl: string;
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
  assistantInstructions?: string;
}

export interface TenantUser {
  id: string;
  name: string;
  email: string;
  /** Empresa de la persona (mandante, constructora, ITO...). */
  company?: string | null;
  isActive: boolean;
  createdAt: string;
  /** Valen en todos los proyectos de la organización. */
  permissions: Permissions;
  /** Se suman en cada proyecto, por id de proyecto. */
  projectPermissions?: Record<string, Permissions>;
}

export interface TenantProject {
  id: string;
  name: string;
  status: "borrador" | "activo" | "archivado";
}

export interface CreateTenantUserInput {
  name: string;
  email: string;
  company?: string | null;
  password: string;
  permissions: Permissions;
}

export interface UpdateTenantUserInput {
  name?: string;
  company?: string | null;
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

export interface PlatformIntegrations {
  assistantProvider: "bedrock" | "disabled";
  assistantModel: string | null;
  storageBackend: "local" | "s3";
  publicBaseUrl: string;
  oauthIssuer: string;
  mcpScopes: string[];
}

export interface McpConnection {
  userId: string;
  clientId: string;
  clientName: string;
  scope: string;
  connectedAt: string;
  lastUsedAt: string;
}

export interface McpInfo {
  mcpUrl: string;
  scopes: string[];
  connections: McpConnection[];
}

export interface ActivityEntry {
  id: number;
  userId: string | null;
  userName: string;
  userEmail: string;
  channel: "web" | "assistant" | "mcp";
  action: string;
  summary: string;
  status: "success" | "denied" | "error";
  details: Record<string, unknown>;
  createdAt: string;
}

export type LlmProvider = "platform" | "bedrock" | "anthropic" | "openai" | "gemini";

export interface LlmProviderOption {
  provider: LlmProvider;
  label: string;
  defaultModel: string | null;
  requiresApiKey: boolean;
}

export interface TenantLlmSettings {
  provider: LlmProvider;
  model: string;
  region: string;
  baseUrl: string;
  hasApiKey: boolean;
  apiKeyHint: string;
  effectiveModel: string | null;
  isReady: boolean;
  options: LlmProviderOption[];
}

export interface UpdateTenantLlmInput {
  provider: LlmProvider;
  model: string;
  region: string;
  baseUrl: string;
  apiKey?: string;
}

export interface TenantLlmTestResult {
  ok: boolean;
  message: string;
  code: string;
  detail: string;
}

export interface LlmModelOption {
  id: string;
  label: string;
}

export interface TenantLlmModels {
  models: LlmModelOption[];
  /** "live": viene del proveedor. "catalog": lista mínima de respaldo. */
  source: "live" | "catalog";
  message: string;
  code: string;
}

export interface ListTenantLlmModelsInput {
  provider: LlmProvider;
  region: string;
  baseUrl: string;
  apiKey?: string;
}
