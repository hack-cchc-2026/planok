"use client";

import { Maximize2, ZoomIn, ZoomOut } from "lucide-react";
import { TransformComponent, TransformWrapper } from "react-zoom-pan-pinch";

import { Button } from "@/shared/ui";
import type { WorkItem, WorkItemStatus, Zone } from "@/types";

import {
  FALLBACK_MARKER_POSITION,
  PLAN_VIEW_BOX,
  WORK_ITEM_MARKER_POSITIONS,
  calculateZoneTone,
} from "../lib";
import { AccessDetails } from "./floor-plan/AccessDetails";
import { BoothDetails } from "./floor-plan/BoothDetails";
import { BuildingShell } from "./floor-plan/BuildingShell";
import { ExitsDetails } from "./floor-plan/ExitsDetails";
import { FloorPlanDefs } from "./floor-plan/FloorPlanDefs";
import { FloorPlanLegend } from "./floor-plan/FloorPlanLegend";
import { PlanAnnotations } from "./floor-plan/PlanAnnotations";
import { StageDetails } from "./floor-plan/StageDetails";
import { StallsDetails } from "./floor-plan/StallsDetails";
import { WorkItemMarker } from "./floor-plan/WorkItemMarker";
import { ZoneOverlay } from "./floor-plan/ZoneOverlay";

const MARKER_LABEL_LEFT_THRESHOLD = 0.7;

interface FloorPlanCanvasProps {
  zones: Zone[];
  workItems: WorkItem[];
  statuses: Record<string, WorkItemStatus>;
  selectedZoneId: string | null;
  selectedWorkItemId: string | null;
  visibleWorkItemIds: ReadonlySet<string> | null;
  onSelectZone: (zoneId: string) => void;
  onSelectWorkItem: (workItemId: string) => void;
}

export function FloorPlanCanvas({
  zones,
  workItems,
  statuses,
  selectedZoneId,
  selectedWorkItemId,
  visibleWorkItemIds,
  onSelectZone,
  onSelectWorkItem,
}: FloorPlanCanvasProps) {
  const zoneById = new Map(zones.map((zone) => [zone.id, zone]));

  function findZoneRect(zoneId: string) {
    return zoneById.get(zoneId)?.floorPlan;
  }

  const stageRect = findZoneRect("z-stage");
  const stallsRect = findZoneRect("z-stalls");
  const accessRect = findZoneRect("z-access");
  const boothRect = findZoneRect("z-booth");
  const exitsRect = findZoneRect("z-exits");

  return (
    <div className="flex w-full min-w-0 flex-col overflow-hidden rounded-2xl border border-line/[0.1] bg-[#f8fafc]">
      <TransformWrapper
        initialScale={1}
        minScale={0.8}
        maxScale={3.2}
        centerOnInit
        doubleClick={{ disabled: true }}
        wheel={{ step: 0.12 }}
      >
        {({ zoomIn, zoomOut, resetTransform }) => (
          <>
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line/[0.08] bg-surface px-3 py-2.5">
              <FloorPlanLegend />

              <div className="flex items-center gap-2">
                <p className="mr-1 text-sm text-content-muted md:hidden">Pellizca para acercar</p>

                <Button variant="secondary" size="icon" aria-label="Alejar el plano" onClick={() => zoomOut()}>
                  <ZoomOut className="h-5 w-5" aria-hidden />
                </Button>
                <Button variant="secondary" size="icon" aria-label="Acercar el plano" onClick={() => zoomIn()}>
                  <ZoomIn className="h-5 w-5" aria-hidden />
                </Button>
                <Button variant="secondary" size="icon" aria-label="Restablecer la vista del plano" onClick={() => resetTransform()}>
                  <Maximize2 className="h-5 w-5" aria-hidden />
                </Button>
              </div>
            </div>

            <div className="blueprint-grid h-[440px] w-full min-w-0 md:h-[clamp(460px,calc(100vh-360px),820px)]">
              <TransformComponent
                wrapperStyle={{ width: "100%", height: "100%" }}
                contentStyle={{ width: "100%", height: "100%" }}
              >
                <svg
                  viewBox={`0 0 ${PLAN_VIEW_BOX.width} ${PLAN_VIEW_BOX.height}`}
                  role="group"
                  aria-label="Plano del auditorio con sus recintos y partidas"
                  className="block h-full w-full min-w-[560px] select-none"
                >
                  <FloorPlanDefs />
                  <BuildingShell />

                  {stageRect && <StageDetails rect={stageRect} />}
                  {stallsRect && <StallsDetails rect={stallsRect} />}
                  {accessRect && <AccessDetails rect={accessRect} />}
                  {boothRect && <BoothDetails rect={boothRect} />}
                  {exitsRect && <ExitsDetails rect={exitsRect} />}

                  <PlanAnnotations />

                  {zones.map((zone) => {
                    const zoneItems = workItems.filter((workItem) => workItem.zoneId === zone.id);
                    const zoneStatuses = zoneItems.map((workItem) => statuses[workItem.id] ?? "pendiente");

                    return (
                      <ZoneOverlay
                        key={zone.id}
                        zone={zone}
                        tone={calculateZoneTone(zoneStatuses)}
                        itemCount={zoneItems.length}
                        completedCount={zoneStatuses.filter((status) => status === "cumplida").length}
                        isSelected={zone.id === selectedZoneId}
                        onSelect={onSelectZone}
                      />
                    );
                  })}

                  {workItems.map((workItem) => {
                    const rect = findZoneRect(workItem.zoneId);

                    if (!rect)
                      return null;

                    const relativePosition
                      = WORK_ITEM_MARKER_POSITIONS[workItem.id] ?? FALLBACK_MARKER_POSITION;

                    return (
                      <WorkItemMarker
                        key={workItem.id}
                        workItemId={workItem.id}
                        name={workItem.name}
                        status={statuses[workItem.id] ?? "pendiente"}
                        x={rect.left + relativePosition.x * rect.width}
                        y={rect.top + relativePosition.y * rect.height}
                        isSelected={workItem.id === selectedWorkItemId}
                        isDimmed={visibleWorkItemIds !== null && !visibleWorkItemIds.has(workItem.id)}
                        labelSide={relativePosition.x > MARKER_LABEL_LEFT_THRESHOLD ? "left" : "right"}
                        onSelect={onSelectWorkItem}
                      />
                    );
                  })}
                </svg>
              </TransformComponent>
            </div>
          </>
        )}
      </TransformWrapper>
    </div>
  );
}
