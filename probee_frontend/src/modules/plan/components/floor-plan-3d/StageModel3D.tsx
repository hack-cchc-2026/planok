import type { FloorPlan } from "@/types";

import { Block3D } from "./Block3D";

interface StageModel3DProps {
  rect: FloorPlan;
}

const SPOTLIGHT_COUNT = 7;

export function StageModel3D({ rect }: StageModel3DProps) {
  const { left, top, width, height } = rect;
  const right = left + width;
  const centerX = left + width / 2;
  const platformDepth = height - 34;
  const lightSpacing = (width - 160) / (SPOTLIGHT_COUNT - 1);

  return (
    <group>
      <Block3D left={left + 8} top={top + 24} width={width - 16} depth={platformDepth} height={8} color="#e4d3b3" />

      <Block3D left={left + 8} top={top + 24} width={26} depth={platformDepth} height={46} elevation={8} color="#d9a5a5" edgeColor="#a87474" />
      <Block3D left={right - 34} top={top + 24} width={26} depth={platformDepth} height={46} elevation={8} color="#d9a5a5" edgeColor="#a87474" />

      <Block3D left={centerX - 130} top={top + 8} width={260} depth={7} height={34} elevation={14} color="#0f172a" edgeColor="#38bdf8" />

      {[left + 52, right - 84].map((speakerX) => (
        <Block3D key={speakerX} left={speakerX} top={top + 74} width={32} depth={30} height={46} elevation={8} color="#1e293b" edgeColor="#94a3b8" />
      ))}

      <Block3D left={left + 70} top={top + 44} width={width - 140} depth={4} height={4} elevation={96} color="#64748b" />

      {Array.from({ length: SPOTLIGHT_COUNT }, (_, index) => (
        <Block3D
          key={index}
          left={left + 74 + index * lightSpacing}
          top={top + 41}
          width={12}
          depth={12}
          height={12}
          elevation={84}
          color="#fcd34d"
          edgeColor="#b45309"
        />
      ))}

      {[left + 110, right - 126].map((outletX) => (
        <Block3D key={outletX} left={outletX} top={top + height - 34} width={16} depth={10} height={12} elevation={8} color="#ffffff" />
      ))}
    </group>
  );
}
