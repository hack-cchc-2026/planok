import type { ActivityEntry, ModuleKey } from "@/types";

export const CHANNEL_LABELS: Record<ActivityEntry["channel"], string> = {
  web: "Web",
  assistant: "Asistente",
  mcp: "Agente MCP",
};

export const CHANNEL_COLORS: Record<ActivityEntry["channel"], string> = {
  web: "#c2410c",
  assistant: "#7c3aed",
  mcp: "#0f766e",
};

export const STATUS_LABELS: Record<ActivityEntry["status"], string> = {
  success: "Hecho",
  denied: "Sin permiso",
  error: "Error",
};

export const STATUS_TONES = {
  success: "success",
  denied: "warning",
  error: "danger",
} as const;

export const MODULE_LABELS: Record<ModuleKey, string> = {
  plan: "Plano",
  evidence: "Auditar",
  review: "Revisión",
  dashboard: "Panel",
  report: "Informe",
  users: "Usuarios",
  assistant: "Asistente",
  mcp: "Agentes MCP",
  budget: "Estados de pago",
};
