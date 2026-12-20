import { Check, Plus } from "lucide-react";

import { PROJECT_STATUS_LABELS, PROJECT_STATUS_TONES } from "@/shared/lib/project-selection";
import { cn } from "@/shared/lib/utils";
import { Badge } from "@/shared/ui";
import type { ProjectSummary } from "@/types";

interface UserMenuProjectsProps {
  projects: readonly ProjectSummary[];
  selectedProjectId: string | null;
  onSelect: (projectId: string) => void;
  onCreate?: () => void;
  onDone: () => void;
}

export function UserMenuProjects({ projects, selectedProjectId, onSelect, onCreate, onDone }: UserMenuProjectsProps) {
  if (projects.length === 0 && !onCreate)
    return null;

  return (
    <div className="border-b border-line/10 p-1.5">
      <p className="px-2.5 pb-1 pt-1.5 text-sm font-semibold uppercase tracking-[0.08em] text-content-faint">
        Proyecto
      </p>
      <ul role="group" aria-label="Proyectos" className="flex max-h-[40vh] flex-col gap-0.5 overflow-y-auto">
        {projects.map((project) => {
          const isSelected = project.id === selectedProjectId;

          return (
            <li key={project.id}>
              <button
                type="button"
                role="menuitemradio"
                aria-checked={isSelected}
                onClick={() => {
                  onDone();
                  onSelect(project.id);
                }}
                className={cn(
                  "flex min-h-11 w-full items-center gap-2 rounded-lg px-2.5 text-left text-base outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
                  isSelected ? "bg-accent/15 font-semibold text-accent" : "font-medium text-content hover:bg-hover/[0.06] hover:text-content-strong",
                )}
              >
                <Check className={cn("h-4 w-4 shrink-0", !isSelected && "invisible")} aria-hidden />
                <span className="min-w-0 flex-1 truncate">{project.name}</span>
                {project.status !== "activo" && (
                  <Badge tone={PROJECT_STATUS_TONES[project.status]} className="px-2 py-0.5">
                    {PROJECT_STATUS_LABELS[project.status]}
                  </Badge>
                )}
              </button>
            </li>
          );
        })}
      </ul>
      {onCreate && (
        <button
          type="button"
          role="menuitem"
          onClick={() => {
            onDone();
            onCreate();
          }}
          className="mt-0.5 flex min-h-11 w-full items-center gap-2 rounded-lg px-2.5 text-left text-base font-medium text-brand-700 outline-none transition-colors duration-150 hover:bg-hover/[0.06] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        >
          <Plus className="h-4 w-4" aria-hidden />
          Nuevo proyecto
        </button>
      )}
    </div>
  );
}
