import { Edges } from "@react-three/drei";

import { toWorldPosition } from "../../lib";

interface Block3DProps {
  left: number;
  top: number;
  width: number;
  depth: number;
  height: number;
  elevation?: number;
  color: string;
  edgeColor?: string;
}

export function Block3D({
  left,
  top,
  width,
  depth,
  height,
  elevation = 0,
  color,
  edgeColor = "#475569",
}: Block3DProps) {
  const [worldX, worldZ] = toWorldPosition(left + width / 2, top + depth / 2);

  return (
    <mesh position={[worldX, elevation + height / 2, worldZ]} castShadow receiveShadow>
      <boxGeometry args={[width, height, depth]} />
      <meshStandardMaterial color={color} roughness={0.7} />
      <Edges color={edgeColor} threshold={20} />
    </mesh>
  );
}
