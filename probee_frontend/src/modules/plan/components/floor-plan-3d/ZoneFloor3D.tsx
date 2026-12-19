import { Edges } from "@react-three/drei";

import { ZONE_TONE_COLORS, type ZoneTone, toWorldPosition } from "../../lib";
import type { Zone } from "@/types";

interface ZoneFloor3DProps {
  zone: Zone;
  tone: ZoneTone;
  isSelected: boolean;
  onSelect: (zoneId: string) => void;
}

export function ZoneFloor3D({ zone, tone, isSelected, onSelect }: ZoneFloor3DProps) {
  const { left, top, width, height } = zone.floorPlan;
  const [worldX, worldZ] = toWorldPosition(left + width / 2, top + height / 2);
  const color = ZONE_TONE_COLORS[tone];

  return (
    <mesh
      position={[worldX, 1.4, worldZ]}
      onClick={(event) => {
        event.stopPropagation();
        onSelect(zone.id);
      }}
      onPointerOver={() => {
        document.body.style.cursor = "pointer";
      }}
      onPointerOut={() => {
        document.body.style.cursor = "auto";
      }}
    >
      <boxGeometry args={[width, 2.8, height]} />
      <meshStandardMaterial color={color} transparent opacity={isSelected ? 0.55 : 0.28} roughness={1} />
      <Edges color={color} threshold={20} />
    </mesh>
  );
}
