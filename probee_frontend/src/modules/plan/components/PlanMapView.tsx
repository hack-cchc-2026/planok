"use client";

import { useState } from "react";

import { Card, CardHeader } from "@/shared/ui";
import type { ProjectOverview, WorkItemStatus, WorkItemStatusNote } from "@/types";

import type { PlanDimension } from "../lib";
import { FloorPlanCanvas } from "./FloorPlanCanvas";
import { FloorPlanCanvas3D } from "./FloorPlanCanvas3D";
import { PlanDimensionToggle } from "./plan-toolbar/PlanDimensionToggle";

interface PlanMapViewProps {
  overview: ProjectOverview;
  statuses: Record<string, WorkItemStatus>;
  statusNotes: Record<string, WorkItemStatusNote[]>;
  visibleWorkItemIds: ReadonlySet<string> | null;
  selectedZoneId: string | null;
  selectedWorkItemId: string | null;
  onSelectZone: (zoneId: string) => void;
  onSelectWorkItem: (workItemId: string) => void;
}

export function PlanMapView({
  overview,
  statuses,
  statusNotes,
  visibleWorkItemIds,
  selectedZoneId,
  selectedWorkItemId,
  onSelectZone,
  onSelectWorkItem,
}: PlanMapViewProps) {
  const [dimension, setDimension] = useState<PlanDimension>("flat");

  const canvasProps = {
    zones: overview.zones,
    workItems: overview.workItems,
    statuses,
    statusNotes,
    selectedZoneId,
    selectedWorkItemId,
    visibleWorkItemIds,
    onSelectZone,
    onSelectWorkItem,
  };

  return (
    <div className="flex min-w-0 shrink-0 flex-col pb-[calc(6rem+env(safe-area-inset-bottom))] md:pb-6">
      <Card className="min-w-0">
        <CardHeader
          title="Planta general"
          description={`${overview.workItems.length} partidas en ${overview.zones.length} recintos`}
          action={<PlanDimensionToggle dimension={dimension} onChange={setDimension} />}
        />

        <div className="min-w-0 p-3 pt-2 md:p-4 md:pt-2">
          {dimension === "flat"
            ? <FloorPlanCanvas {...canvasProps} />
            : <FloorPlanCanvas3D {...canvasProps} />}
        </div>
      </Card>
    </div>
  );
}
