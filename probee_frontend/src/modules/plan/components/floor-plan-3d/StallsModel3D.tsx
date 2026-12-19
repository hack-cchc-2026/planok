import { useLayoutEffect, useMemo, useRef } from "react";
import { Object3D, type InstancedMesh } from "three";

import type { FloorPlan } from "@/types";

import { buildSeatLayout, SEAT_HEIGHT, SEAT_WIDTH, toWorldPosition } from "../../lib";
import { Block3D } from "./Block3D";

interface StallsModel3DProps {
  rect: FloorPlan;
}

const SEAT_BASE_HEIGHT = 9;
const SEAT_BACK_HEIGHT = 15;
const SEAT_BACK_DEPTH = 4;
const SEAT_COLOR = "#8da0cf";

export function StallsModel3D({ rect }: StallsModel3DProps) {
  const baseRef = useRef<InstancedMesh>(null);
  const backRef = useRef<InstancedMesh>(null);
  const layout = useMemo(() => buildSeatLayout(rect), [rect]);

  useLayoutEffect(() => {
    const dummy = new Object3D();

    layout.seats.forEach((seat, index) => {
      const [worldX, worldZ] = toWorldPosition(seat.x + SEAT_WIDTH / 2, seat.y + SEAT_HEIGHT / 2);

      dummy.position.set(worldX, SEAT_BASE_HEIGHT / 2 + 2, worldZ);
      dummy.updateMatrix();
      baseRef.current?.setMatrixAt(index, dummy.matrix);

      dummy.position.set(worldX, SEAT_BACK_HEIGHT / 2 + 2, worldZ + SEAT_HEIGHT / 2 - SEAT_BACK_DEPTH / 2);
      dummy.updateMatrix();
      backRef.current?.setMatrixAt(index, dummy.matrix);
    });

    if (baseRef.current)
      baseRef.current.instanceMatrix.needsUpdate = true;

    if (backRef.current)
      backRef.current.instanceMatrix.needsUpdate = true;
  }, [layout]);

  return (
    <group>
      <Block3D left={rect.left} top={rect.top} width={rect.width} depth={rect.height} height={2} color="#dfe6f5" edgeColor="#c5d0ea" />

      <instancedMesh ref={baseRef} args={[undefined, undefined, layout.seats.length]} castShadow receiveShadow>
        <boxGeometry args={[SEAT_WIDTH, SEAT_BASE_HEIGHT, SEAT_HEIGHT]} />
        <meshStandardMaterial color={SEAT_COLOR} roughness={0.8} />
      </instancedMesh>

      <instancedMesh ref={backRef} args={[undefined, undefined, layout.seats.length]} castShadow receiveShadow>
        <boxGeometry args={[SEAT_WIDTH, SEAT_BACK_HEIGHT, SEAT_BACK_DEPTH]} />
        <meshStandardMaterial color="#6f83b8" roughness={0.8} />
      </instancedMesh>

      {[rect.left + 34, rect.left + rect.width - 62].map((diffuserX) =>
        [rect.top + 90, rect.top + 200].map((diffuserY) => (
          <Block3D
            key={`${diffuserX}-${diffuserY}`}
            left={diffuserX}
            top={diffuserY}
            width={28}
            depth={28}
            height={4}
            elevation={44}
            color="#ffffff"
            edgeColor="#0e7490"
          />
        )),
      )}
    </group>
  );
}
