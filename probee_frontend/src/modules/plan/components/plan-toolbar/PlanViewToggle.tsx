"use client";

import { cn } from "@/shared/lib/utils";
import { DashboardIcon, LayersIcon } from "@/shared/ui/icons";

import type { PlanViewMode } from "../../lib";

interface PlanViewToggleProps {
  view: PlanViewMode;
  onChange: (view: PlanViewMode) => void;
}

const OPTIONS: ReadonlyArray<{
  value: PlanViewMode;
  label: string;
  Icon: typeof DashboardIcon;
}> = [
  { value: "plan", label: "Plano", Icon: DashboardIcon },
  { value: "kanban", label: "Kanban", Icon: LayersIcon },
];

export function PlanViewToggle({ view, onChange }: PlanViewToggleProps) {
  return (
    <div
      role="group"
      aria-label="Vista de partidas"
      className="flex h-11 shrink-0 items-center gap-1 rounded-full border border-line/15 bg-elevated p-1 shadow-sm"
    >
      {OPTIONS.map(({ value, label, Icon }) => {
        const isSelected = view === value;

        return (
          <button
            key={value}
            type="button"
            aria-pressed={isSelected}
            aria-label={`Ver como ${label}`}
            title={label}
            onClick={() => onChange(value)}
            className={cn(
              "flex h-9 w-9 items-center justify-center rounded-full outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
              isSelected ? "bg-accent/15 text-accent" : "text-content-muted hover:text-content-strong",
            )}
          >
            <Icon className="h-[18px] w-[18px]" />
          </button>
        );
      })}
    </div>
  );
}
