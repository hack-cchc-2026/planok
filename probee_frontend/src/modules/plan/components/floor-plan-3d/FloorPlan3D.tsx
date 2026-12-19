"use client";

import { OrbitControls } from "@react-three/drei";
import { Canvas } from "@react-three/fiber";
import { Maximize2, ZoomIn, ZoomOut } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, type ElementRef } from "react";

import { Button } from "@/shared/ui";
import type { WorkItem, WorkItemStatus, WorkItemStatusNote, Zone } from "@/types";

import {
  calculateZoneTone,
  FALLBACK_MARKER_POSITION,
  toWorldPosition,
  WORK_ITEM_MARKER_POSITIONS,
} from "../../lib";
import { FloorPlanLegend } from "../floor-plan/FloorPlanLegend";
import { OverlayAnchors } from "./OverlayAnchors";
import type { OverlayAnchor, OverlayElementMap } from "./overlay-anchors";
import { OverlayItem } from "./OverlayItem";
import { Scene3D } from "./Scene3D";
import { WorkItemPinButton } from "./WorkItemPinButton";
import { ZoneLabelButton } from "./ZoneLabelButton";

const INITIAL_CAMERA_POSITION: [number, number, number] = [0, 88, 98];
const ZOOM_IN_FACTOR = 0.8;
const ZOOM_OUT_FACTOR = 1.25;
const PIN_ELEVATION = 30;
const LABEL_ELEVATION = 70;
const LABEL_TOP_OFFSET = 14;

interface FloorPlan3DProps {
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

export function FloorPlan3D({
  zones,
  workItems,
  statuses,
  statusNotes,
  selectedZoneId,
  selectedWorkItemId,
  visibleWorkItemIds,
  onSelectZone,
  onSelectWorkItem,
}: FloorPlan3DProps) {
  const controlsRef = useRef<ElementRef<typeof OrbitControls>>(null);
  const elementsRef = useRef<OverlayElementMap>(new Map());

  useEffect(() => () => {
    document.body.style.cursor = "auto";
  }, []);

  const registerElement = useCallback((id: string, element: HTMLElement | null) => {
    if (element)
      elementsRef.current.set(id, element);
    else
      elementsRef.current.delete(id);
  }, []);

  const anchors = useMemo<OverlayAnchor[]>(() => {
    const zoneAnchors = zones.map((zone) => {
      const [worldX, worldZ] = toWorldPosition(
        zone.floorPlan.left + zone.floorPlan.width / 2,
        zone.floorPlan.top + LABEL_TOP_OFFSET,
      );

      return { id: `zone-${zone.id}`, position: [worldX, LABEL_ELEVATION, worldZ] as [number, number, number], isCentered: true };
    });

    const pinAnchors = workItems.flatMap((workItem) => {
      const zone = zones.find((candidate) => candidate.id === workItem.zoneId);

      if (!zone)
        return [];

      const relative = WORK_ITEM_MARKER_POSITIONS[workItem.id] ?? FALLBACK_MARKER_POSITION;
      const [worldX, worldZ] = toWorldPosition(
        zone.floorPlan.left + relative.x * zone.floorPlan.width,
        zone.floorPlan.top + relative.y * zone.floorPlan.height,
      );

      return [{ id: `pin-${workItem.id}`, position: [worldX, PIN_ELEVATION, worldZ] as [number, number, number], isCentered: true }];
    });

    return [...zoneAnchors, ...pinAnchors];
  }, [zones, workItems]);

  function zoomBy(factor: number) {
    const controls = controlsRef.current;

    if (!controls)
      return;

    const offset = controls.object.position.clone().sub(controls.target).multiplyScalar(factor);

    controls.object.position.copy(controls.target).add(offset);
    controls.update();
  }

  function resetView() {
    const controls = controlsRef.current;

    if (!controls)
      return;

    controls.object.position.set(...INITIAL_CAMERA_POSITION);
    controls.target.set(0, 0, 0);
    controls.update();
  }

  return (
    <div className="flex w-full min-w-0 flex-col overflow-hidden rounded-2xl border border-line/[0.1] bg-[#f8fafc] md:min-h-[360px] md:flex-1">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line/[0.08] bg-surface px-3 py-2.5">
        <FloorPlanLegend />

        <div className="flex items-center gap-2">
          <Button variant="secondary" size="icon" aria-label="Alejar el modelo" onClick={() => zoomBy(ZOOM_OUT_FACTOR)}>
            <ZoomOut className="h-5 w-5" aria-hidden />
          </Button>
          <Button variant="secondary" size="icon" aria-label="Acercar el modelo" onClick={() => zoomBy(ZOOM_IN_FACTOR)}>
            <ZoomIn className="h-5 w-5" aria-hidden />
          </Button>
          <Button variant="secondary" size="icon" aria-label="Restablecer la vista del modelo" onClick={resetView}>
            <Maximize2 className="h-5 w-5" aria-hidden />
          </Button>
        </div>
      </div>

      <div className="relative h-[440px] w-full min-w-0 md:h-auto md:min-h-0 md:flex-1">
        <Canvas
          shadows
          dpr={[1, 2]}
          camera={{ position: INITIAL_CAMERA_POSITION, fov: 30, near: 1, far: 800 }}
          gl={{ alpha: true, antialias: true }}
          aria-label="Modelo 3D del auditorio"
        >
          <Scene3D
            zones={zones}
            workItems={workItems}
            statuses={statuses}
            selectedZoneId={selectedZoneId}
            onSelectZone={onSelectZone}
          />

          <OverlayAnchors anchors={anchors} elements={elementsRef.current} />

          <OrbitControls
            ref={controlsRef}
            makeDefault
            enableDamping
            dampingFactor={0.1}
            minDistance={30}
            maxDistance={240}
            maxPolarAngle={Math.PI / 2.1}
            target={[0, 0, 0]}
          />
        </Canvas>

        <div className="pointer-events-none absolute inset-0 overflow-hidden">
          {zones.map((zone) => {
            const zoneStatuses = workItems
              .filter((workItem) => workItem.zoneId === zone.id)
              .map((workItem) => statuses[workItem.id] ?? "pendiente");

            return (
              <OverlayItem key={zone.id} id={`zone-${zone.id}`} onRegister={registerElement}>
                <ZoneLabelButton
                  zone={zone}
                  tone={calculateZoneTone(zoneStatuses)}
                  completedCount={zoneStatuses.filter((status) => status === "cumplida").length}
                  itemCount={zoneStatuses.length}
                  isSelected={zone.id === selectedZoneId}
                  onSelect={onSelectZone}
                />
              </OverlayItem>
            );
          })}

          {workItems.map((workItem) => (
            <OverlayItem key={workItem.id} id={`pin-${workItem.id}`} onRegister={registerElement}>
              <WorkItemPinButton
                workItemId={workItem.id}
                name={workItem.name}
                status={statuses[workItem.id] ?? "pendiente"}
                statusNotes={statusNotes[workItem.id]}
                isSelected={workItem.id === selectedWorkItemId}
                isDimmed={visibleWorkItemIds !== null && !visibleWorkItemIds.has(workItem.id)}
                onSelect={onSelectWorkItem}
              />
            </OverlayItem>
          ))}
        </div>

        <p className="pointer-events-none absolute bottom-3 left-3 rounded-lg bg-slate-900/75 px-2.5 py-1.5 text-sm text-white">
          <span className="hidden md:inline">Arrastra para girar · rueda para acercar</span>
          <span className="md:hidden">Un dedo gira · dos dedos acercan</span>
        </p>
      </div>
    </div>
  );
}
