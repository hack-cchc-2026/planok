import { TrendingDown, TrendingUp } from "lucide-react";

import { formatDecimal } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";
import { ProgressBar } from "@/shared/ui";
import type { Dashboard } from "@/types";

import { KpiCard } from "./KpiCard";

interface DeviationCardProps {
  dashboard: Dashboard;
}

export function DeviationCard({ dashboard }: DeviationCardProps) {
  const isBehind = dashboard.deviationPoints < 0;
  const points = Math.abs(dashboard.deviationPoints);
  const headline = dashboard.deviationPoints === 0
    ? "La obra va según el plan."
    : `La obra va ${formatDecimal(points)} puntos ${isBehind ? "bajo" : "sobre"} el plan.`;

  return (
    <KpiCard icon={isBehind ? TrendingDown : TrendingUp} label="Desvío" tone={isBehind ? "danger" : "success"}>
      <div className="flex flex-col gap-3">
        <p className={cn("tabular text-3xl font-semibold tracking-tight", isBehind ? "text-red-700" : "text-emerald-700")}>
          {`${dashboard.deviationPoints > 0 ? "+" : ""}${formatDecimal(dashboard.deviationPoints)} pts`}
        </p>
        <p className="text-base text-content md:text-sm">{headline}</p>
        <ProgressBar
          value={dashboard.actualProgress}
          plannedValue={dashboard.plannedProgress}
          label="Avance real frente al plan"
          tone={isBehind ? "danger" : "success"}
          className="h-2.5"
        />
        <p className="text-sm text-content-muted">
          {`La marca oscura indica el plan: ${formatDecimal(dashboard.plannedProgress)} %.`}
        </p>
      </div>
    </KpiCard>
  );
}
