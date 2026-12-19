import type { ActivityEntry } from "@/types";

export const CHANNEL_LABELS: Record<ActivityEntry["channel"], string> = {
  web: "Web",
  assistant: "Asistente",
  mcp: "Agente MCP",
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
