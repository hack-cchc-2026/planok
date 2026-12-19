import type { ProjectStatus } from "@/types";

import type { StatusTone } from "../constants";

export const PROJECT_STATUS_LABELS: Record<ProjectStatus, string> = {
  borrador: "Borrador",
  activo: "Activo",
  archivado: "Archivado",
};

export const PROJECT_STATUS_TONES: Record<ProjectStatus, StatusTone> = {
  borrador: "warning",
  activo: "success",
  archivado: "neutral",
};
