import { Plus } from "lucide-react";
import { useId } from "react";

import { PROJECT_STATUS_LABELS } from "@/shared/lib/project-selection";
import { ChevronUpDownIcon } from "@/shared/ui/icons";
import type { ProjectSummary } from "@/types";

interface UserMenuProjectsProps {
  projects: readonly ProjectSummary[];
  selectedProjectId: string | null;
  onSelect: (projectId: string) => void;
  onCreate?: () => void;
  onDone: () => void;
}

export function UserMenuProjects({ projects, selectedProjectId, onSelect, onCreate, onDone }: UserMenuProjectsProps) {
  const selectId = useId();

  if (projects.length === 0 && !onCreate)
    return null;

  return (
    <div className="flex flex-col gap-2 border-b border-line/10 px-3.5 py-3">
      {projects.length > 0 && (
        <>
          <label htmlFor={selectId} className="text-sm font-semibold uppercase tracking-[0.08em] text-content-faint">
            Proyecto
          </label>
          <div className="relative">
            <select
              id={selectId}
              value={selectedProjectId ?? ""}
              onChange={(event) => {
                onDone();
                onSelect(event.target.value);
              }}
              className="h-11 w-full appearance-none truncate rounded-xl border border-line/15 bg-surface pl-3 pr-9 text-base text-content-strong outline-none focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30"
            >
              {selectedProjectId === null && <option value="" disabled>Elegir proyecto</option>}
              {projects.map((project) => (
                <option key={project.id} value={project.id}>
                  {project.status === "activo" ? project.name : `${project.name} (${PROJECT_STATUS_LABELS[project.status]})`}
                </option>
              ))}
            </select>
            <ChevronUpDownIcon className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-content-faint" />
          </div>
        </>
      )}
      {onCreate && (
        <button
          type="button"
          role="menuitem"
          onClick={() => {
            onDone();
            onCreate();
          }}
          className="-mx-1 flex min-h-11 items-center gap-2 rounded-lg px-1 text-left text-base font-medium text-brand-700 outline-none transition-colors duration-150 hover:bg-hover/[0.06] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
        >
          <Plus className="h-4 w-4" aria-hidden />
          Nuevo proyecto
        </button>
      )}
    </div>
  );
}
