import type { LucideIcon } from "lucide-react";

import { cn } from "@/shared/lib/utils";

interface IndicatorChipProps {
  icon: LucideIcon;
  value: string;
  label: string;
  srLabel: string;
  showLabel?: boolean;
}

export function IndicatorChip({
  icon: Icon,
  value,
  label,
  srLabel,
  showLabel = true,
}: IndicatorChipProps) {
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-full border border-line/[0.08] bg-surface/60 px-2.5 py-1"
      title={srLabel}
    >
      <Icon className="h-4 w-4 shrink-0 text-content-muted" aria-hidden />
      <span className="tabular text-xs font-semibold text-content-strong">{value}</span>
      <span className={cn("whitespace-nowrap text-xs text-content-muted", showLabel ? "hidden sm:inline" : "hidden")}>
        {label}
      </span>
      <span className="sr-only">{srLabel}</span>
    </span>
  );
}
