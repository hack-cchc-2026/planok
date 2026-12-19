import type { ProjectSummary } from "@/types";

/**
 * Proyecto que se muestra: el guardado en la sesión si sigue existiendo; si no, el primer
 * proyecto activo (la lista llega ordenada por fecha de creación) y, sin activos, el primero.
 */
export function resolveSelectedProjectId(
  projects: readonly ProjectSummary[],
  storedProjectId: string | null | undefined,
): string | null {
  if (storedProjectId && projects.some((project) => project.id === storedProjectId))
    return storedProjectId;

  const firstActive = projects.find((project) => project.status === "activo");

  return firstActive?.id ?? projects[0]?.id ?? null;
}
