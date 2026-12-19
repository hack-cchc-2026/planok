import type { FloorPlan } from "@/types";

interface StageDetailsProps {
  rect: FloorPlan;
}

const TRUSS_LIGHT_COUNT = 7;

export function StageDetails({ rect }: StageDetailsProps) {
  const { left, top, width, height } = rect;
  const right = left + width;
  const bottom = top + height;
  const centerX = left + width / 2;
  const trussY = top + 46;
  const lightSpacing = (width - 160) / (TRUSS_LIGHT_COUNT - 1);

  return (
    <g>
      <path
        d={`M${left + 8} ${top + 24}H${right - 8}V${bottom - 10}Q${centerX} ${bottom + 26} ${left + 8} ${bottom - 10}Z`}
        fill="url(#plan-wood)"
        stroke="#94a3b8"
        strokeWidth={2}
      />

      <rect x={left + 8} y={top + 24} width={26} height={height - 40} fill="url(#plan-curtain)" stroke="#a87474" strokeWidth={1.5} />
      <rect x={right - 34} y={top + 24} width={26} height={height - 40} fill="url(#plan-curtain)" stroke="#a87474" strokeWidth={1.5} />

      <rect x={centerX - 130} y={top + 10} width={260} height={9} rx={3} fill="#0f172a" />
      <rect x={centerX - 126} y={top + 12} width={252} height={3} rx={1.5} fill="#38bdf8" opacity={0.55} />

      <path d={`M${left + 70} ${trussY}H${right - 70}`} stroke="#64748b" strokeWidth={2} strokeDasharray="10 6" />
      {Array.from({ length: TRUSS_LIGHT_COUNT }, (_, index) => {
        const lightX = left + 80 + index * lightSpacing;

        return (
          <g key={lightX}>
            <circle cx={lightX} cy={trussY} r={9} fill="#fff7d6" stroke="#b45309" strokeWidth={1.6} />
            <circle cx={lightX} cy={trussY} r={3.5} fill="#f59e0b" />
          </g>
        );
      })}

      {[left + 52, right - 84].map((speakerX) => (
        <g key={speakerX}>
          <rect x={speakerX} y={top + 74} width={32} height={46} rx={5} fill="#1e293b" />
          <circle cx={speakerX + 16} cy={top + 104} r={10} fill="none" stroke="#94a3b8" strokeWidth={1.8} />
          <circle cx={speakerX + 16} cy={top + 104} r={4} fill="#94a3b8" />
          <circle cx={speakerX + 16} cy={top + 84} r={4.5} fill="none" stroke="#94a3b8" strokeWidth={1.8} />
        </g>
      ))}

      {[left + 110, right - 126].map((outletX) => (
        <g key={outletX}>
          <rect x={outletX} y={bottom - 34} width={16} height={16} rx={3} fill="#fff" stroke="#334155" strokeWidth={1.6} />
          <circle cx={outletX + 5} cy={bottom - 26} r={1.6} fill="#334155" />
          <circle cx={outletX + 11} cy={bottom - 26} r={1.6} fill="#334155" />
          <path d={`M${outletX + 4} ${bottom - 21}h8`} stroke="#334155" strokeWidth={1.4} />
        </g>
      ))}

      <path d={`M${centerX - 150} ${bottom + 6}Q${centerX} ${bottom + 34} ${centerX + 150} ${bottom + 6}`} fill="none" stroke="#94a3b8" strokeWidth={1.5} strokeDasharray="4 5" />
    </g>
  );
}
