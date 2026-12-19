import { CalendarClock, ClipboardCheck } from "lucide-react";

import { formatLongDate } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";

import { IndicatorChip } from "./IndicatorChip";

export type DataMode = "live" | "demo";

const DATA_MODE_CONFIG: Record<DataMode, { label: string; dot: string }> = {
  live: { label: "Datos en vivo", dot: "bg-emerald-500" },
  demo: { label: "Datos de ejemplo", dot: "bg-amber-500" },
};

interface TopbarIndicatorsProps {
  dataMode: DataMode;
  pendingReviewCount: number;
  /** Fecha de trabajo del proyecto: la de corte o la de hoy. */
  today: string | null;
  hasCutoffDate: boolean;
  compact?: boolean;
}

export function TopbarIndicators({
  dataMode,
  pendingReviewCount,
  today,
  hasCutoffDate,
  compact = false,
}: TopbarIndicatorsProps) {
  const mode = DATA_MODE_CONFIG[dataMode];

  return (
    <div className="flex items-center gap-1.5 sm:gap-2">
      <span
        className="inline-flex items-center gap-2 rounded-full border border-line/[0.08] bg-surface/60 py-1 pl-2 pr-2.5 sm:pr-3"
        title={mode.label}
      >
        <span className="relative flex h-2 w-2 shrink-0">
          <span className={cn("relative inline-flex h-2 w-2 rounded-full", mode.dot)} />
        </span>

        <span className={cn("whitespace-nowrap text-xs font-medium text-content", compact ? "hidden" : "hidden sm:inline")}>
          {mode.label}
        </span>
        <span className="sr-only">{mode.label}</span>
      </span>

      <span aria-hidden className="hidden h-4 w-px bg-line/[0.1] sm:block" />

      <IndicatorChip
        icon={ClipboardCheck}
        value={String(pendingReviewCount)}
        label="por revisar"
        srLabel={`${pendingReviewCount} evidencias por revisar`}
        showLabel={!compact}
      />

      {!compact && today && (
        <IndicatorChip
          icon={CalendarClock}
          value={formatLongDate(today)}
          label={hasCutoffDate ? "fecha de corte" : "hoy"}
          srLabel={`${hasCutoffDate ? "Fecha de corte" : "Hoy"}: ${formatLongDate(today)}`}
        />
      )}
    </div>
  );
}
