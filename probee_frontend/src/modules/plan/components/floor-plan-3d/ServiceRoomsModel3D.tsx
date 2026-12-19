import type { FloorPlan } from "@/types";

import { Block3D } from "./Block3D";

interface ServiceRoomsModel3DProps {
  accessRect: FloorPlan;
  boothRect: FloorPlan;
  exitsRect: FloorPlan;
}

const DOOR_LEFT = 400;
const DOOR_RIGHT = 600;
const DOOR_Y = 664;
const LEAF_LENGTH = 100;

export function ServiceRoomsModel3D({ accessRect, boothRect, exitsRect }: ServiceRoomsModel3DProps) {
  return (
    <group>
      <Block3D left={DOOR_LEFT + 40} top={DOOR_Y - 52} width={120} depth={34} height={2} elevation={2} color="#cbd5e1" edgeColor="#94a3b8" />

      <Block3D left={DOOR_LEFT - 2} top={DOOR_Y - LEAF_LENGTH} width={4} depth={LEAF_LENGTH} height={46} color="#475569" />
      <Block3D left={DOOR_RIGHT - 2} top={DOOR_Y - LEAF_LENGTH} width={4} depth={LEAF_LENGTH} height={46} color="#475569" />

      <Block3D left={accessRect.left + 148} top={accessRect.top + 14} width={104} depth={5} height={26} elevation={30} color="#0f172a" edgeColor="#fca46b" />

      <Block3D left={boothRect.left + 70} top={boothRect.top + 40} width={120} depth={38} height={22} color="#e2e8f0" />
      {[0, 1, 2].map((monitorIndex) => (
        <Block3D
          key={monitorIndex}
          left={boothRect.left + 78 + monitorIndex * 36}
          top={boothRect.top + 46}
          width={28}
          depth={5}
          height={14}
          elevation={22}
          color="#0f172a"
          edgeColor="#38bdf8"
        />
      ))}
      <Block3D left={boothRect.left + 119} top={boothRect.top + 88} width={22} depth={22} height={14} color="#94a3b8" />
      <Block3D left={boothRect.left + boothRect.width - 62} top={boothRect.top + 22} width={38} depth={32} height={62} color="#1e293b" edgeColor="#38bdf8" />

      <Block3D left={exitsRect.left + 26} top={exitsRect.top + 88} width={74} depth={5} height={24} elevation={30} color="#15803d" edgeColor="#bbf7d0" />
      <Block3D left={exitsRect.left + exitsRect.width - 56} top={exitsRect.top + exitsRect.height - 42} width={14} depth={14} height={22} color="#dc2626" edgeColor="#fecaca" />
    </group>
  );
}
