import type { ProjectCard, ProjectStatus } from "@/types";

export type ProjectStatusFilter = ProjectStatus | "all";

export type ProjectSort = "name-asc" | "name-desc" | "progress-desc" | "progress-asc" | "work-items-desc";

export const PROJECT_SORT_OPTIONS: ReadonlyArray<{ value: ProjectSort; label: string }> = [
  { value: "name-asc", label: "Nombre A–Z" },
  { value: "name-desc", label: "Nombre Z–A" },
  { value: "progress-desc", label: "Mayor avance" },
  { value: "progress-asc", label: "Menor avance" },
  { value: "work-items-desc", label: "Más partidas" },
];

export const DEFAULT_PROJECT_SORT: ProjectSort = "name-asc";

function normalize(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036F]/g, "").toLowerCase();
}

function compareProjects(first: ProjectCard, second: ProjectCard, sort: ProjectSort): number {
  if (sort === "progress-desc")
    return second.actualProgress - first.actualProgress;

  if (sort === "progress-asc")
    return first.actualProgress - second.actualProgress;

  if (sort === "work-items-desc")
    return second.workItemCount - first.workItemCount;

  const byName = first.name.localeCompare(second.name, "es");

  return sort === "name-desc" ? -byName : byName;
}

export function filterProjects(
  projects: ProjectCard[],
  query: string,
  status: ProjectStatusFilter,
  sort: ProjectSort,
): ProjectCard[] {
  const normalizedQuery = normalize(query.trim());

  return projects
    .filter((project) => {
      const matchesStatus = status === "all" || project.status === status;
      const matchesQuery = !normalizedQuery
        || normalize(`${project.name} ${project.address ?? ""}`).includes(normalizedQuery);

      return matchesStatus && matchesQuery;
    })
    .sort((first, second) => compareProjects(first, second, sort) || first.name.localeCompare(second.name, "es"));
}
