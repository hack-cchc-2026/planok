"use client";

import { ChevronUpDownIcon } from "@/shared/ui/icons";
import type { ProjectStatus, ProjectSummary } from "@/types";

const STATUS_SUFFIX: Record<ProjectStatus, string> = {
  activo: "",
  borrador: " (borrador)",
  archivado: " (archivado)",
};

interface ProjectSelectorProps {
  projects: readonly ProjectSummary[];
  selectedProjectId: string | null;
  onChange: (projectId: string) => void;
}

export function ProjectSelector({ projects, selectedProjectId, onChange }: ProjectSelectorProps) {
  if (projects.length === 0)
    return null;

  return (
    <div className="relative min-w-0 max-w-[11rem] sm:max-w-[16rem]">
      <select
        value={selectedProjectId ?? ""}
        onChange={(event) => onChange(event.target.value)}
        aria-label="Proyecto"
        title="Proyecto"
        className="h-9 w-full appearance-none truncate rounded-full border border-line/15 bg-elevated pl-3 pr-8 text-sm font-medium text-content-strong shadow-sm outline-none transition-colors duration-150 hover:border-line/25 focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30"
      >
        {projects.map((project) => (
          <option key={project.id} value={project.id}>
            {`${project.name}${STATUS_SUFFIX[project.status]}`}
          </option>
        ))}
      </select>

      <ChevronUpDownIcon className="pointer-events-none absolute right-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-content-faint" />
    </div>
  );
}
