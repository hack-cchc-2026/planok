"use client";

import { usePopover } from "@/shared/lib/hooks";
import { cn } from "@/shared/lib/utils";
import { SortIcon } from "@/shared/ui/icons";

import { WORK_ITEM_SORT_OPTIONS, type WorkItemSort } from "@/shared/lib/work-item-filters";

interface SortPopoverProps {
  sort: WorkItemSort;
  onChange: (sort: WorkItemSort) => void;
}

export function SortPopover({ sort, onChange }: SortPopoverProps) {
  const { isOpen, toggle, close, containerRef, triggerRef, popoverId } = usePopover();

  return (
    <div ref={containerRef} className="relative">
      <button
        ref={triggerRef}
        type="button"
        aria-haspopup="dialog"
        aria-expanded={isOpen}
        aria-controls={isOpen ? popoverId : undefined}
        aria-label="Ordenar"
        onClick={toggle}
        className="flex h-11 w-11 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
      >
        <SortIcon className="h-[18px] w-[18px]" />
      </button>

      {isOpen && (
        <div
          id={popoverId}
          role="dialog"
          aria-label="Ordenar partidas"
          className="absolute right-0 top-[calc(100%+0.5rem)] z-50 w-56 rounded-xl border border-line/10 bg-elevated p-1.5 shadow-menu"
        >
          <div role="radiogroup" aria-label="Ordenar partidas">
            {WORK_ITEM_SORT_OPTIONS.map((option) => {
              const isSelected = option.sort.field === sort.field && option.sort.direction === sort.direction;

              return (
                <button
                  key={option.label}
                  type="button"
                  role="radio"
                  aria-checked={isSelected}
                  onClick={() => {
                    onChange(option.sort);
                    close();
                  }}
                  className={cn(
                    "flex min-h-[40px] w-full items-center justify-between gap-2 rounded-lg px-2.5 text-sm font-medium outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
                    isSelected
                      ? "bg-accent/15 text-accent"
                      : "text-content hover:bg-hover/[0.06] hover:text-content-strong",
                  )}
                >
                  {option.label}
                  {isSelected && <span aria-hidden className="h-1.5 w-1.5 rounded-full bg-accent" />}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
