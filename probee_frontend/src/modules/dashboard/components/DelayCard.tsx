import { Clock3 } from "lucide-react";

import { formatDecimal } from "@/shared/lib/format";
import type { Dashboard } from "@/types";

import { KpiCard } from "./KpiCard";

interface DelayCardProps {
  dashboard: Dashboard;
}

export function DelayCard({ dashboard }: DelayCardProps) {
  const lateCount = dashboard.lateWorkItems.length;
  const hasDelay = dashboard.deviationDays > 0;

  return (
    <KpiCard icon={Clock3} label="Desfase" tone={hasDelay ? "danger" : "neutral"}>
      <div className="flex flex-col gap-3">
        <p className="tabular text-3xl font-semibold tracking-tight text-content-strong">
          {`${formatDecimal(dashboard.deviationDays)} días`}
        </p>
        <p className="text-base text-content md:text-sm">
          Promedio de atraso de las partidas vencidas.
        </p>
        <p className="rounded-xl bg-canvas px-3 py-2.5 text-base text-content md:text-sm">
          <span className="tabular font-semibold text-content-strong">{lateCount}</span>
          {lateCount === 1 ? " partida atrasada hoy" : " partidas atrasadas hoy"}
        </p>
      </div>
    </KpiCard>
  );
}
