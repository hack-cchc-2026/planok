import type { ProjectStatus, ProjectSummary } from "@/types";

const STATUS_SUFFIX: Record<ProjectStatus, string> = {
  activo: "",
  borrador: " (borrador)",
  archivado: " (archivado)",
};

/** Nombre del proyecto con su estado cuando no está activo. */
export function formatProjectName(project: Pick<ProjectSummary, "name" | "status">): string {
  return `${project.name}${STATUS_SUFFIX[project.status]}`;
}
