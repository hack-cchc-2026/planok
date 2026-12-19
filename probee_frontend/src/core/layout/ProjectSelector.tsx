"use client";

import { Plus } from "lucide-react";

import { formatProjectName } from "@/shared/lib/project-selection";
import { ChevronUpDownIcon } from "@/shared/ui/icons";
import type { ProjectSummary } from "@/types";

interface ProjectSelectorProps {
  projects: readonly ProjectSummary[];
  selectedProjectId: string | null;
  onChange: (projectId: string) => void;
  /** Solo llega cuando la persona puede crear proyectos. */
  onCreate?: () => void;
}

export function ProjectSelector({ projects, selectedProjectId, onChange, onCreate }: ProjectSelectorProps) {
  if (projects.length === 0 && !onCreate)
    return null;

  return (
    <div className="flex min-w-0 items-center gap-1.5">
      {projects.length > 0 && (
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
                {formatProjectName(project)}
              </option>
            ))}
          </select>

          <ChevronUpDownIcon className="pointer-events-none absolute right-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-content-faint" />
        </div>
      )}

      {onCreate && (
        <button
          type="button"
          onClick={onCreate}
          aria-label="Nuevo proyecto"
          title="Nuevo proyecto"
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:ring-2 focus-visible:ring-accent/30"
        >
          <Plus className="h-4 w-4" aria-hidden />
        </button>
      )}
    </div>
  );
}
