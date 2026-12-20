"use client";

import { Archive, CheckCircle2, FileUp, MoreVertical, Pencil, Users, type LucideIcon } from "lucide-react";
import { useEffect, useRef } from "react";

import { usePopover } from "@/shared/lib/hooks";
import { cn } from "@/shared/lib/utils";

export interface ProjectMenuAction {
  key: string;
  label: string;
  accessibleLabel: string;
  icon: LucideIcon;
  tone?: "default" | "danger";
  disabled?: boolean;
  title?: string;
  onSelect: () => void;
}

export const PROJECT_ACTION_ICONS = {
  edit: Pencil,
  import: FileUp,
  activate: CheckCircle2,
  archive: Archive,
  people: Users,
} as const;

interface ProjectCardMenuProps {
  projectName: string;
  isBusy: boolean;
  actions: ProjectMenuAction[];
}

export function ProjectCardMenu({ projectName, isBusy, actions }: ProjectCardMenuProps) {
  const { isOpen, toggle, close, containerRef, triggerRef, popoverId } = usePopover();
  const firstItemRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (isOpen)
      firstItemRef.current?.focus();
  }, [isOpen]);

  if (actions.length === 0)
    return null;

  return (
    <div ref={containerRef} className="relative z-10">
      <button
        ref={triggerRef}
        type="button"
        aria-haspopup="menu"
        aria-expanded={isOpen}
        aria-controls={isOpen ? popoverId : undefined}
        aria-label={`Más acciones de ${projectName}`}
        onClick={toggle}
        className="-mr-2 flex h-11 w-11 items-center justify-center rounded-full text-content-muted outline-none transition-colors duration-150 hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:h-9 md:w-9"
      >
        <MoreVertical className="h-5 w-5" aria-hidden />
      </button>
      {isOpen && (
        <div
          id={popoverId}
          role="menu"
          aria-label={`Acciones de ${projectName}`}
          className="absolute right-0 top-[calc(100%+0.375rem)] z-50 w-56 rounded-xl border border-line/10 bg-elevated p-1.5 shadow-menu"
        >
          {actions.map((action, index) => {
            const Icon = action.icon;

            return (
              <div key={action.key}>
                {action.tone === "danger" && index > 0 && <div aria-hidden className="mx-1 my-1 h-px bg-line/10" />}
                <button
                  ref={index === 0 ? firstItemRef : undefined}
                  type="button"
                  role="menuitem"
                  disabled={isBusy || action.disabled}
                  title={action.title}
                  aria-label={action.accessibleLabel}
                  onClick={() => {
                    close();
                    action.onSelect();
                  }}
                  className={cn(
                    "flex min-h-11 w-full items-center gap-2.5 rounded-lg px-2.5 text-left text-base font-medium outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-60 md:min-h-10 md:text-sm",
                    action.tone === "danger"
                      ? "text-red-700 hover:bg-red-50"
                      : "text-content hover:bg-hover/[0.06] hover:text-content-strong",
                  )}
                >
                  <Icon className="h-[18px] w-[18px] shrink-0" aria-hidden />
                  {action.label}
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
