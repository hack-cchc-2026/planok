export interface AssistantAttachment {
  fileId: string;
  filename: string;
  kind: string;
  url: string | null;
}

export interface AssistantToolCall {
  toolUseId: string;
  name: string;
  title: string;
  status: "success" | "error" | "pending";
}

export interface AssistantMessage {
  id: number;
  role: "user" | "assistant";
  text: string;
  attachments: AssistantAttachment[];
  toolCalls: AssistantToolCall[];
  createdAt: string;
}

export interface AssistantConversationSummary {
  id: string;
  title: string;
  createdAt: string;
  updatedAt: string;
}

export interface AssistantConversation extends AssistantConversationSummary {
  messages: AssistantMessage[];
}

export interface AssistantStatus {
  isAvailable: boolean;
  canWrite: boolean;
  model: string | null;
  acceptedFiles: string[];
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
  canWrite: boolean;
  connections: McpConnection[];
}

export interface ActivityEntry {
  id: number;
  userId: string | null;
  userName: string;
  userEmail: string;
  channel: "web" | "assistant" | "mcp";
  action: string;
  module: string | null;
  summary: string;
  status: "success" | "denied" | "error";
  details: Record<string, unknown>;
  createdAt: string;
}

export interface TenantUserSummary {
  id: string;
  name: string;
  email: string;
}
