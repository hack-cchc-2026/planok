"use client";

import { usePopover } from "@/shared/lib/hooks";
import { WORK_ITEM_STATUS_LABELS } from "@/shared/lib/constants";
import { cn } from "@/shared/lib/utils";
import { FilterIcon } from "@/shared/ui/icons";
import type { WorkItemStatus } from "@/types";

import { STATUS_FILTER_ORDER } from "@/shared/lib/work-item-filters";

interface StatusFilterProps {
  selectedStatus: WorkItemStatus | null;
  onChange: (status: WorkItemStatus | null) => void;
}

export function StatusFilter({ selectedStatus, onChange }: StatusFilterProps) {
  const { isOpen, toggle, close, containerRef, triggerRef, popoverId } = usePopover();
  const isActive = selectedStatus !== null;

  const options: ReadonlyArray<{ value: WorkItemStatus | null; label: string }> = [
    { value: null, label: "Todos los estados" },
    ...STATUS_FILTER_ORDER.map((status) => ({
      value: status,
      label: WORK_ITEM_STATUS_LABELS[status],
    })),
  ];

  return (
    <div ref={containerRef} className="relative">
      <button
        ref={triggerRef}
        type="button"
        aria-haspopup="dialog"
        aria-expanded={isOpen}
        aria-controls={isOpen ? popoverId : undefined}
        aria-label={isActive ? "Filtrar (filtros activos)" : "Filtrar"}
        onClick={toggle}
        className="relative flex h-11 w-11 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
      >
        <FilterIcon className="h-[18px] w-[18px]" />

        {isActive && (
          <span aria-hidden className="absolute right-2 top-2 h-2 w-2 rounded-full bg-accent ring-2 ring-elevated" />
        )}
      </button>

      {isOpen && (
        <div
          id={popoverId}
          role="dialog"
          aria-label="Filtrar partidas"
          className="absolute right-0 top-[calc(100%+0.5rem)] z-50 w-60 rounded-xl border border-line/10 bg-elevated p-1.5 shadow-menu"
        >
          <div role="radiogroup" aria-label="Filtrar por estado">
            {options.map((option) => {
              const isSelected = option.value === selectedStatus;

              return (
                <button
                  key={option.value ?? "all"}
                  type="button"
                  role="radio"
                  aria-checked={isSelected}
                  onClick={() => {
                    onChange(option.value);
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
