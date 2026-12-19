"use client";

import { useState } from "react";

import { formatDecimal } from "@/shared/lib/format";
import { ErrorState, LoadingState } from "@/shared/ui";

import { useDashboardData } from "../hooks";
import { filterLateWorkItems } from "../lib";
import { KpiCard } from "./KpiCard";
import { LateWorkItemList } from "./LateWorkItemList";
import { ProgressCurveChart } from "./ProgressCurveChart";
import { ZoneFilter } from "./ZoneFilter";

export function DashboardView() {
  const { data, error, isLoading, reload } = useDashboardData();
  const [selectedZoneId, setSelectedZoneId] = useState<string | null>(null);

  if (isLoading)
    return <LoadingState message="Cargando el panel..." />;

  if (error)
    return <ErrorState message={error} onRetry={reload} />;

  if (!data)
    return null;

  const { overview, dashboard } = data;
  const lateWorkItems = filterLateWorkItems(dashboard.lateWorkItems, selectedZoneId);

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-8 p-4">
      <header className="flex flex-col gap-1">
        <h1 className="text-2xl font-semibold text-gray-900">Panel de avance</h1>
        <p className="text-base text-gray-700">{overview.project.name}</p>
      </header>

      <section aria-label="Indicadores" className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <KpiCard label="Avance del plan" value={`${dashboard.plannedProgress} %`} />
        <KpiCard label="Avance real" value={`${dashboard.actualProgress} %`} />
        <KpiCard
          label="Desviación"
          value={`${dashboard.deviationPoints} puntos`}
          hint="Real menos plan"
        />
        <KpiCard
          label="Desviación en días"
          value={`${formatDecimal(dashboard.deviationDays)} días`}
          hint="Promedio ponderado"
        />
      </section>

      <section aria-labelledby="curve-title" className="flex flex-col gap-3">
        <h2 id="curve-title" className="text-xl font-semibold text-gray-900">
          Avance acumulado
        </h2>

        <ProgressCurveChart
          curve={dashboard.curve}
          today={overview.project.simulatedToday}
        />
      </section>

      <section aria-labelledby="late-title" className="flex flex-col gap-4">
        <h2 id="late-title" className="text-xl font-semibold text-gray-900">
          Partidas atrasadas
        </h2>

        <ZoneFilter
          zones={overview.zones}
          selectedZoneId={selectedZoneId}
          onChange={setSelectedZoneId}
        />

        <LateWorkItemList lateWorkItems={lateWorkItems} zones={overview.zones} />
      </section>
    </div>
  );
}
