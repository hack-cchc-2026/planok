import { Grid } from "@react-three/drei";

import type { WorkItem, WorkItemStatus, Zone } from "@/types";

import {
  BUILDING_BOUNDS,
  calculateZoneTone,
  SCENE_SCALE,
} from "../../lib";
import { Block3D } from "./Block3D";
import { BuildingWalls3D } from "./BuildingWalls3D";
import { ServiceRoomsModel3D } from "./ServiceRoomsModel3D";
import { StageModel3D } from "./StageModel3D";
import { StallsModel3D } from "./StallsModel3D";
import { ZoneFloor3D } from "./ZoneFloor3D";

interface Scene3DProps {
  zones: Zone[];
  workItems: WorkItem[];
  statuses: Record<string, WorkItemStatus>;
  selectedZoneId: string | null;
  onSelectZone: (zoneId: string) => void;
}

export function Scene3D({
  zones,
  workItems,
  statuses,
  selectedZoneId,
  onSelectZone,
}: Scene3DProps) {
  const zoneById = new Map(zones.map((zone) => [zone.id, zone]));
  const stage = zoneById.get("z-stage");
  const stalls = zoneById.get("z-stalls");
  const access = zoneById.get("z-access");
  const booth = zoneById.get("z-booth");
  const exits = zoneById.get("z-exits");
  const { left, top, right, bottom } = BUILDING_BOUNDS;

  return (
    <>
      <ambientLight intensity={1.15} />
      <hemisphereLight args={["#ffffff", "#cbd5e1", 0.6]} />
      <directionalLight
        position={[40, 80, 45]}
        intensity={1.5}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-70}
        shadow-camera-right={70}
        shadow-camera-top={70}
        shadow-camera-bottom={-70}
        shadow-camera-near={1}
        shadow-camera-far={220}
      />

      <group scale={SCENE_SCALE}>
        <Grid
          position={[0, -0.6, 0]}
          infiniteGrid
          cellSize={20}
          cellThickness={0.7}
          cellColor="#d5deed"
          sectionSize={100}
          sectionThickness={1}
          sectionColor="#b7c6e2"
          fadeDistance={1800}
          fadeStrength={1.4}
        />

        <Block3D
          left={left}
          top={top}
          width={right - left}
          depth={bottom - top}
          height={2}
          color="#e7ecf4"
          edgeColor="#cbd5e1"
        />

        {stage && <StageModel3D rect={stage.floorPlan} />}
        {stalls && <StallsModel3D rect={stalls.floorPlan} />}
        {access && booth && exits && (
          <ServiceRoomsModel3D
            accessRect={access.floorPlan}
            boothRect={booth.floorPlan}
            exitsRect={exits.floorPlan}
          />
        )}

        <BuildingWalls3D />

        {zones.map((zone) => {
          const zoneStatuses = workItems
            .filter((workItem) => workItem.zoneId === zone.id)
            .map((workItem) => statuses[workItem.id] ?? "pendiente");

          return (
            <ZoneFloor3D
              key={zone.id}
              zone={zone}
              tone={calculateZoneTone(zoneStatuses)}
              isSelected={zone.id === selectedZoneId}
              onSelect={onSelectZone}
            />
          );
        })}
      </group>
    </>
  );
}
