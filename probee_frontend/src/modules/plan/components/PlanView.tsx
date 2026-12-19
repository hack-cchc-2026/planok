"use client";

import { Map } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import { Card, CardHeader, EmptyState, ErrorState, PageHeader, PageSkeleton } from "@/shared/ui";

import { usePlanData } from "../hooks";
import { findLatestEvidences } from "../lib";
import { FloorPlanCanvas } from "./FloorPlanCanvas";
import { ZoneInspector } from "./ZoneInspector";

export function PlanView() {
  const { data, error, isLoading, reload } = usePlanData();
  const [selectedZoneId, setSelectedZoneId] = useState<string | null>(null);
  const [selectedWorkItemId, setSelectedWorkItemId] = useState<string | null>(null);
  const inspectorRef = useRef<HTMLElement>(null);
  const requestedWorkItemId = useSearchParams().get("workItem");

  const latestEvidences = useMemo(
    () => findLatestEvidences(data?.evidences ?? []),
    [data],
  );

  useEffect(() => {
    const requestedWorkItem = data?.overview.workItems.find(
      (workItem) => workItem.id === requestedWorkItemId,
    );

    if (!requestedWorkItem)
      return;

    setSelectedZoneId(requestedWorkItem.zoneId);
    setSelectedWorkItemId(requestedWorkItem.id);
  }, [data, requestedWorkItemId]);

  useEffect(() => {
    if (selectedZoneId)
      inspectorRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [selectedZoneId]);

  if (isLoading)
    return <PageSkeleton />;

  if (error)
    return <ErrorState message={error} onRetry={reload} />;

  if (!data || data.overview.zones.length === 0) {
    return (
      <EmptyState
        icon={Map}
        title="Todavía no hay recintos"
        message="Cuando se cargue el proyecto, el plano aparecerá aquí."
      />
    );
  }

  const { overview, dashboard } = data;
  const selectedZone = overview.zones.find((zone) => zone.id === selectedZoneId) ?? null;
  const zoneWorkItems = overview.workItems.filter((workItem) => workItem.zoneId === selectedZoneId);

  function handleSelectZone(zoneId: string) {
    setSelectedZoneId(zoneId);
    setSelectedWorkItemId(null);
  }

  function handleSelectWorkItem(workItemId: string) {
    const workItem = overview.workItems.find((candidate) => candidate.id === workItemId);

    if (!workItem)
      return;

    setSelectedZoneId(workItem.zoneId);
    setSelectedWorkItemId(workItemId);
  }

  return (
    <div className="mx-auto flex w-full min-w-0 max-w-[1400px] flex-col gap-6 p-4 md:p-8">
      <PageHeader
        title="Plano del auditorio"
        description="Cada recinto muestra su estado. Toca un recinto o un pin para ver las partidas y su evidencia."
      />

      <Card className="min-w-0">
        <CardHeader
          title="Planta general"
          description={`${overview.workItems.length} partidas en ${overview.zones.length} recintos`}
        />

        <div className="min-w-0 p-3 pt-2 md:p-4 md:pt-2">
          <FloorPlanCanvas
            zones={overview.zones}
            workItems={overview.workItems}
            statuses={dashboard.statuses}
            selectedZoneId={selectedZoneId}
            selectedWorkItemId={selectedWorkItemId}
            onSelectZone={handleSelectZone}
            onSelectWorkItem={handleSelectWorkItem}
          />
        </div>
      </Card>

      <aside ref={inspectorRef} aria-label="Detalle del recinto" className="scroll-mt-24">
        <ZoneInspector
          zone={selectedZone}
          workItems={zoneWorkItems}
          statuses={dashboard.statuses}
          latestEvidences={latestEvidences}
          simulatedToday={overview.project.simulatedToday}
          selectedWorkItemId={selectedWorkItemId}
          onSelectWorkItem={handleSelectWorkItem}
        />
      </aside>
    </div>
  );
}
