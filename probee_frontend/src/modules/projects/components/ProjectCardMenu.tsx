"use client";

import { MoreVertical, Pencil } from "lucide-react";
import { useEffect, useRef } from "react";

import { usePopover } from "@/shared/lib/hooks";

interface ProjectCardMenuProps {
  projectName: string;
  isBusy: boolean;
  onEdit: () => void;
}

export function ProjectCardMenu({ projectName, isBusy, onEdit }: ProjectCardMenuProps) {
  const { isOpen, toggle, close, containerRef, triggerRef, popoverId } = usePopover();
  const firstItemRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (isOpen)
      firstItemRef.current?.focus();
  }, [isOpen]);

  function handleEdit() {
    close();
    onEdit();
  }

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
          className="absolute right-0 top-[calc(100%+0.375rem)] z-50 w-52 rounded-xl border border-line/10 bg-elevated p-1.5 shadow-menu"
        >
          <button
            ref={firstItemRef}
            type="button"
            role="menuitem"
            disabled={isBusy}
            onClick={handleEdit}
            aria-label={`Editar ${projectName}`}
            className="flex min-h-11 w-full items-center gap-2.5 rounded-lg px-2.5 text-left text-base font-medium text-content outline-none transition-colors duration-150 hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-60 md:min-h-10 md:text-sm"
          >
            <Pencil className="h-[18px] w-[18px] shrink-0" aria-hidden />
            Editar proyecto
          </button>
        </div>
      )}
    </div>
  );
}
