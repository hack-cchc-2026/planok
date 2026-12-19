import { useFrame } from "@react-three/fiber";
import { Vector3 } from "three";

import { SCENE_SCALE } from "../../lib";
import type { OverlayAnchor, OverlayElementMap } from "./overlay-anchors";

const MAX_Z_INDEX = 1000;

interface OverlayAnchorsProps {
  anchors: OverlayAnchor[];
  elements: OverlayElementMap;
}

export function OverlayAnchors({ anchors, elements }: OverlayAnchorsProps) {
  useFrame(({ camera, size }) => {
    const projected = new Vector3();

    for (const anchor of anchors) {
      const element = elements.get(anchor.id);

      if (!element)
        continue;

      projected
        .set(anchor.position[0], anchor.position[1], anchor.position[2])
        .multiplyScalar(SCENE_SCALE)
        .project(camera);

      const isBehindCamera = projected.z > 1;
      const screenX = (projected.x * 0.5 + 0.5) * size.width;
      const screenY = (-projected.y * 0.5 + 0.5) * size.height;
      const centering = anchor.isCentered ? " translate(-50%, -50%)" : "";

      element.style.visibility = isBehindCamera ? "hidden" : "visible";
      element.style.transform = `translate(${screenX.toFixed(1)}px, ${screenY.toFixed(1)}px)${centering}`;
      element.style.zIndex = String(Math.round((1 - projected.z) * MAX_Z_INDEX));
    }
  });

  return null;
}
