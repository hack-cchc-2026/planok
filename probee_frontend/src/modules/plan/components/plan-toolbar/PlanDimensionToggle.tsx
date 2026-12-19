"use client";

import { Box, Map } from "lucide-react";

import { cn } from "@/shared/lib/utils";

import type { PlanDimension } from "../../lib";

interface PlanDimensionToggleProps {
  dimension: PlanDimension;
  onChange: (dimension: PlanDimension) => void;
}

const OPTIONS: ReadonlyArray<{
  value: PlanDimension;
  label: string;
  title: string;
  Icon: typeof Map;
}> = [
  { value: "flat", label: "Plana", title: "Vista plana", Icon: Map },
  { value: "3d", label: "3D", title: "Vista general en 3D", Icon: Box },
];

export function PlanDimensionToggle({ dimension, onChange }: PlanDimensionToggleProps) {
  return (
    <div
      role="group"
      aria-label="Tipo de vista del plano"
      className="flex h-11 shrink-0 items-center gap-1 rounded-full border border-line/15 bg-elevated p-1 shadow-sm"
    >
      {OPTIONS.map(({ value, label, title, Icon }) => {
        const isSelected = dimension === value;

        return (
          <button
            key={value}
            type="button"
            aria-pressed={isSelected}
            title={title}
            onClick={() => onChange(value)}
            className={cn(
              "flex h-9 items-center gap-1.5 rounded-full px-3 text-sm font-medium outline-none transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
              isSelected ? "bg-accent/15 text-accent" : "text-content-muted hover:text-content-strong",
            )}
          >
            <Icon className="h-[18px] w-[18px]" aria-hidden />
            {label}
          </button>
        );
      })}
    </div>
  );
}
