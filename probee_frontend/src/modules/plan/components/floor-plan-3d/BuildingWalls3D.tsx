import { Edges } from "@react-three/drei";

import { segmentToBox, WALL_SEGMENTS } from "../../lib";

const WALL_COLOR = "#7b88a1";
const EDGE_COLOR = "#46536b";

export function BuildingWalls3D() {
  return (
    <group>
      {WALL_SEGMENTS.map((segment) => {
        const box = segmentToBox(segment);

        return (
          <mesh
            key={`${segment.x1}-${segment.y1}-${segment.x2}-${segment.y2}`}
            position={box.position}
            castShadow
            receiveShadow
          >
            <boxGeometry args={box.size} />
            <meshStandardMaterial color={WALL_COLOR} roughness={0.85} />
            <Edges color={EDGE_COLOR} threshold={20} />
          </mesh>
        );
      })}
    </group>
  );
}
