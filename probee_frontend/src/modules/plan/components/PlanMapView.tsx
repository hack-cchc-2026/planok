"use client";

import { useEffect, useRef } from "react";

import { Card, CardHeader } from "@/shared/ui";
import type { Evidence, ProjectOverview, WorkItem, WorkItemStatus } from "@/types";

import { FloorPlanCanvas } from "./FloorPlanCanvas";
import { ZoneInspector } from "./ZoneInspector";

interface PlanMapViewProps {
  overview: ProjectOverview;
  statuses: Record<string, WorkItemStatus>;
  latestEvidences: Record<string, Evidence>;
  zoneWorkItems: WorkItem[];
  visibleWorkItemIds: ReadonlySet<string> | null;
  selectedZoneId: string | null;
  selectedWorkItemId: string | null;
  onSelectZone: (zoneId: string) => void;
  onSelectWorkItem: (workItemId: string) => void;
}

export function PlanMapView({
  overview,
  statuses,
  latestEvidences,
  zoneWorkItems,
  visibleWorkItemIds,
  selectedZoneId,
  selectedWorkItemId,
  onSelectZone,
  onSelectWorkItem,
}: PlanMapViewProps) {
  const inspectorRef = useRef<HTMLElement>(null);
  const selectedZone = overview.zones.find((zone) => zone.id === selectedZoneId) ?? null;

  useEffect(() => {
    if (selectedZoneId)
      inspectorRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [selectedZoneId]);

  return (
    <div className="flex min-w-0 flex-col gap-6 pb-6">
      <Card className="min-w-0">
        <CardHeader
          title="Planta general"
          description={`${overview.workItems.length} partidas en ${overview.zones.length} recintos`}
        />

        <div className="min-w-0 p-3 pt-2 md:p-4 md:pt-2">
          <FloorPlanCanvas
            zones={overview.zones}
            workItems={overview.workItems}
            statuses={statuses}
            selectedZoneId={selectedZoneId}
            selectedWorkItemId={selectedWorkItemId}
            visibleWorkItemIds={visibleWorkItemIds}
            onSelectZone={onSelectZone}
            onSelectWorkItem={onSelectWorkItem}
          />
        </div>
      </Card>

      <aside ref={inspectorRef} aria-label="Detalle del recinto" className="scroll-mt-4">
        <ZoneInspector
          zone={selectedZone}
          workItems={zoneWorkItems}
          statuses={statuses}
          latestEvidences={latestEvidences}
          simulatedToday={overview.project.simulatedToday}
          selectedWorkItemId={selectedWorkItemId}
          onSelectWorkItem={onSelectWorkItem}
        />
      </aside>
    </div>
  );
}
