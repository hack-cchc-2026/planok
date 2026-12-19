"use client";

import { useMemo, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/shared/ui";
import type { WorkItemStatus } from "@/types";

import { usePlanData } from "../hooks";
import { FloorPlanMap } from "./FloorPlanMap";
import { ZoneWorkItemList } from "./ZoneWorkItemList";

export function PlanView() {
  const { data, error, isLoading, reload } = usePlanData();
  const [selectedZoneId, setSelectedZoneId] = useState<string | null>(null);

  const zoneStatuses = useMemo(() => {
    const statusesByZone: Record<string, WorkItemStatus[]> = {};

    if (!data)
      return statusesByZone;

    for (const workItem of data.overview.workItems) {
      const status = data.dashboard.statuses[workItem.id] ?? "pendiente";

      statusesByZone[workItem.zoneId] = [
        ...(statusesByZone[workItem.zoneId] ?? []),
        status,
      ];
    }

    return statusesByZone;
  }, [data]);

  if (isLoading)
    return <LoadingState message="Cargando el plano..." />;

  if (error)
    return <ErrorState message={error} onRetry={reload} />;

  if (!data || data.overview.zones.length === 0)
    return <EmptyState message="Todavía no hay recintos cargados." />;

  const selectedZone = data.overview.zones.find((zone) => zone.id === selectedZoneId);

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6 p-4">
      <header className="flex flex-col gap-1">
        <h1 className="text-2xl font-semibold text-gray-900">Plano</h1>
        <p className="text-base text-gray-700">
          Toca un recinto para ver sus partidas.
        </p>
      </header>

      <FloorPlanMap
        zones={data.overview.zones}
        zoneStatuses={zoneStatuses}
        selectedZoneId={selectedZoneId}
        onSelectZone={setSelectedZoneId}
      />

      {selectedZone
        ? (
            <ZoneWorkItemList
              zone={selectedZone}
              workItems={data.overview.workItems.filter(
                (workItem) => workItem.zoneId === selectedZone.id,
              )}
              statuses={data.dashboard.statuses}
            />
          )
        : (
            <EmptyState message="Elige un recinto en el plano." />
          )}
    </div>
  );
}
