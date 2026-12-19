"use client";

import { Expand, Minimize2, RotateCcw, ZoomIn, ZoomOut } from "lucide-react";
import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { TransformComponent, TransformWrapper } from "react-zoom-pan-pinch";

import { Button } from "@/shared/ui";
import { cn } from "@/shared/lib/utils";
import type { WorkItem, WorkItemStatus, WorkItemStatusNote, Zone } from "@/types";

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
  statusNotes: Record<string, WorkItemStatusNote[]>;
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
  statusNotes,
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
  const [isExpanded, setIsExpanded] = useState(false);

  useEffect(() => {
    if (!isExpanded)
      return;

    const previousOverflow = document.body.style.overflow;

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape")
        setIsExpanded(false);
    }

    document.body.style.overflow = "hidden";
    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.body.style.overflow = previousOverflow;
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isExpanded]);

  const canvas = (
    <div
      className={cn(
        "flex w-full min-w-0 flex-col overflow-hidden bg-[#f8fafc]",
        isExpanded
          ? "fixed inset-0 z-40 pb-[env(safe-area-inset-bottom)] pt-[env(safe-area-inset-top)]"
          : "rounded-2xl border border-line/[0.1] md:min-h-[360px] md:flex-1",
      )}
    >
      <TransformWrapper
        initialScale={1}
        minScale={1}
        maxScale={6}
        centerOnInit
        limitToBounds
        doubleClick={{ mode: "zoomIn", step: 0.8 }}
        wheel={{ step: 0.12 }}
        pinch={{ step: 5 }}
      >
        {({ zoomIn, zoomOut, resetTransform }) => (
          <>
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line/[0.08] bg-surface px-3 py-2.5">
              <FloorPlanLegend />

              <div className="flex items-center gap-2">

                <Button variant="secondary" size="icon" aria-label="Alejar el plano" onClick={() => zoomOut()}>
                  <ZoomOut className="h-5 w-5" aria-hidden />
                </Button>
                <Button variant="secondary" size="icon" aria-label="Acercar el plano" onClick={() => zoomIn()}>
                  <ZoomIn className="h-5 w-5" aria-hidden />
                </Button>
                <Button variant="secondary" size="icon" aria-label="Restablecer la vista del plano" onClick={() => resetTransform()}>
                  <RotateCcw className="h-5 w-5" aria-hidden />
                </Button>
                <Button
                  variant="secondary"
                  size="icon"
                  aria-label={isExpanded ? "Salir de pantalla completa" : "Ver el plano en pantalla completa"}
                  onClick={() => setIsExpanded((current) => !current)}
                >
                  {isExpanded ? <Minimize2 className="h-5 w-5" aria-hidden /> : <Expand className="h-5 w-5" aria-hidden />}
                </Button>
              </div>
            </div>

            <div
              className={cn(
                "blueprint-grid w-full min-w-0",
                isExpanded
                  ? "min-h-0 flex-1"
                  : "h-[clamp(300px,52dvh,520px)] md:h-auto md:min-h-0 md:flex-1",
              )}
            >
              <TransformComponent
                wrapperStyle={{ width: "100%", height: "100%" }}
                contentStyle={{ width: "100%", height: "100%" }}
              >
                <svg
                  viewBox={`0 0 ${PLAN_VIEW_BOX.width} ${PLAN_VIEW_BOX.height}`}
                  role="group"
                  aria-label="Plano del auditorio con sus recintos y partidas"
                  className="block h-full w-full select-none"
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
                    const rect = workItem.zoneId ? findZoneRect(workItem.zoneId) : null;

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
                        statusNotes={statusNotes[workItem.id]}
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

  return isExpanded ? createPortal(canvas, document.body) : canvas;
}
