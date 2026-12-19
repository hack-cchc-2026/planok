import { TrendingDown, TrendingUp } from "lucide-react";

import { formatDecimal } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";
import { Card, ProgressBar } from "@/shared/ui";
import type { Dashboard } from "@/types";

import { StatusBreakdown } from "./StatusBreakdown";

interface SummaryCardProps {
  dashboard: Dashboard;
}

export function SummaryCard({ dashboard }: SummaryCardProps) {
  const isBehind = dashboard.deviationPoints < 0;
  const TrendIcon = isBehind ? TrendingDown : TrendingUp;
  const points = Math.abs(dashboard.deviationPoints);
  const direction = isBehind ? "bajo" : "sobre";

  const headline = dashboard.deviationPoints === 0
    ? "La obra va según el plan."
    : `La obra va ${points} puntos ${direction} el plan.`;

  const iconClasses = isBehind
    ? "bg-red-50 text-red-700 ring-red-600/20"
    : "bg-emerald-50 text-emerald-700 ring-emerald-600/20";

  return (
    <Card className="overflow-hidden">
      <div className="flex flex-col gap-6 p-5 md:p-6">
        <div className="flex items-start gap-3">
          <span className={cn("flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ring-1 ring-inset", iconClasses)}>
            <TrendIcon className="h-6 w-6" aria-hidden />
          </span>

          <div className="flex flex-col gap-0.5">
            <h2 className="text-xl font-semibold tracking-tight text-content-strong">
              {headline}
            </h2>
            <p className="text-sm text-content-muted">
              {`El desfase promedio de las partidas vencidas es de ${formatDecimal(dashboard.deviationDays)} días.`}
            </p>
          </div>
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          <div className="flex flex-col gap-2.5">
            <div className="flex items-baseline justify-between">
              <span className="text-sm font-medium text-content-muted">Avance real</span>
              <span className="tabular text-3xl font-semibold tracking-tight text-content-strong">
                {`${dashboard.actualProgress} %`}
              </span>
            </div>

            <ProgressBar
              value={dashboard.actualProgress}
              plannedValue={dashboard.plannedProgress}
              label="Avance real frente al plan"
              tone={isBehind ? "danger" : "success"}
              className="h-3"
            />

            <p className="text-sm text-content-muted">
              {`La marca oscura indica el plan: ${dashboard.plannedProgress} %.`}
            </p>
          </div>

          <dl className="grid grid-cols-3 gap-3">
            <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3">
              <dt className="text-sm text-content-muted">Plan</dt>
              <dd className="tabular text-xl font-semibold text-content-strong">
                {`${dashboard.plannedProgress} %`}
              </dd>
            </div>

            <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3">
              <dt className="text-sm text-content-muted">Desvío</dt>
              <dd className={cn("tabular whitespace-nowrap text-xl font-semibold", isBehind ? "text-red-700" : "text-emerald-700")}>
                {`${dashboard.deviationPoints > 0 ? "+" : ""}${dashboard.deviationPoints} pts`}
              </dd>
            </div>

            <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3">
              <dt className="text-sm text-content-muted">Desfase</dt>
              <dd className="tabular text-xl font-semibold text-content-strong">
                {`${formatDecimal(dashboard.deviationDays)} d`}
              </dd>
            </div>
          </dl>
        </div>
      </div>

      <div className="border-t border-line/[0.08] bg-canvas/60 px-5 py-4 md:px-6">
        <StatusBreakdown statuses={dashboard.statuses} />
      </div>
    </Card>
  );
}
