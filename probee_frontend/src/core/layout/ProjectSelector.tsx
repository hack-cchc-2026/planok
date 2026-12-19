"use client";

import { Check, Plus } from "lucide-react";
import { useEffect, useId, useRef, useState } from "react";

import { PROJECT_STATUS_LABELS, PROJECT_STATUS_TONES } from "@/shared/lib/project-selection";
import { cn } from "@/shared/lib/utils";
import { Badge } from "@/shared/ui";
import { ChevronUpDownIcon } from "@/shared/ui/icons";
import type { ProjectSummary } from "@/types";

interface ProjectSelectorProps {
  projects: readonly ProjectSummary[];
  selectedProjectId: string | null;
  onChange: (projectId: string) => void;
  /** Solo llega cuando la persona puede crear proyectos (plan:write). */
  onCreate?: () => void;
}

export function ProjectSelector({ projects, selectedProjectId, onChange, onCreate }: ProjectSelectorProps) {
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const listId = useId();
  const selectedProject = projects.find((project) => project.id === selectedProjectId) ?? null;

  useEffect(() => {
    if (!isOpen)
      return;

    function handlePointerDown(event: PointerEvent) {
      if (!containerRef.current?.contains(event.target as Node))
        setIsOpen(false);
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape")
        setIsOpen(false);
    }

    document.addEventListener("pointerdown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.removeEventListener("pointerdown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen]);

  if (projects.length === 0 && !onCreate)
    return null;

  function choose(projectId: string) {
    setIsOpen(false);
    onChange(projectId);
  }

  function create() {
    setIsOpen(false);
    onCreate?.();
  }

  return (
    <div ref={containerRef} className="relative min-w-0">
      <button
        type="button"
        onClick={() => setIsOpen((current) => !current)}
        aria-haspopup="listbox"
        aria-expanded={isOpen}
        aria-controls={listId}
        aria-label={selectedProject ? `Proyecto: ${selectedProject.name}` : "Elegir proyecto"}
        className="flex h-9 min-w-0 max-w-[13rem] items-center gap-2 rounded-full border border-line/15 bg-elevated pl-3 pr-2 text-sm font-medium text-content-strong shadow-sm outline-none transition-colors duration-150 hover:border-line/25 focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 sm:max-w-[20rem]"
      >
        <span className="truncate">{selectedProject?.name ?? "Elegir proyecto"}</span>
        {selectedProject && selectedProject.status !== "activo" && (
          <Badge tone={PROJECT_STATUS_TONES[selectedProject.status]} className="hidden px-2 py-0.5 sm:inline-flex">
            {PROJECT_STATUS_LABELS[selectedProject.status]}
          </Badge>
        )}
        <ChevronUpDownIcon className="h-4 w-4 shrink-0 text-content-faint" />
      </button>

      {isOpen && (
        <div className="absolute left-0 top-11 z-40 w-[min(22rem,calc(100vw-2rem))] rounded-2xl border border-line/10 bg-elevated p-1.5 shadow-xl">
          <p className="px-2.5 pb-1 pt-1.5 text-[0.6875rem] font-semibold uppercase tracking-[0.08em] text-content-faint">
            Proyectos de la organización
          </p>

          <ul id={listId} role="listbox" aria-label="Proyectos" className="flex max-h-[60vh] flex-col gap-0.5 overflow-y-auto">
            {projects.map((project) => {
              const isSelected = project.id === selectedProjectId;

              return (
                <li key={project.id} role="option" aria-selected={isSelected}>
                  <button
                    type="button"
                    onClick={() => choose(project.id)}
                    className={cn(
                      "flex min-h-[44px] w-full items-center gap-2 rounded-xl px-2.5 text-left text-sm outline-none transition-colors duration-150 focus-visible:ring-2 focus-visible:ring-accent/30",
                      isSelected ? "bg-brand-50 font-semibold text-content-strong" : "text-content hover:bg-hover/[0.06]",
                    )}
                  >
                    <Check className={cn("h-4 w-4 shrink-0 text-brand-700", !isSelected && "invisible")} aria-hidden />
                    <span className="min-w-0 flex-1 truncate">{project.name}</span>
                    <Badge tone={PROJECT_STATUS_TONES[project.status]} className="px-2 py-0.5">
                      {PROJECT_STATUS_LABELS[project.status]}
                    </Badge>
                  </button>
                </li>
              );
            })}
          </ul>

          {onCreate && (
            <div className="mt-1 border-t border-line/10 pt-1">
              <button
                type="button"
                onClick={create}
                className="flex min-h-[44px] w-full items-center gap-2 rounded-xl px-2.5 text-left text-sm font-medium text-brand-700 outline-none transition-colors duration-150 hover:bg-hover/[0.06] focus-visible:ring-2 focus-visible:ring-accent/30"
              >
                <Plus className="h-4 w-4" aria-hidden />
                Nuevo proyecto
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
