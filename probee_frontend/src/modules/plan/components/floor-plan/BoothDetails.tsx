import type { FloorPlan } from "@/types";

interface BoothDetailsProps {
  rect: FloorPlan;
}

const DOOR_LEAF_LENGTH = 40;

export function BoothDetails({ rect }: BoothDetailsProps) {
  const { left, top, width } = rect;
  const right = left + width;
  const hingeY = top + 26;

  return (
    <g>
      <path d={`M${left} ${hingeY}V${hingeY + DOOR_LEAF_LENGTH}`} stroke="#fbfdff" strokeWidth={8} />
      <path d={`M${left} ${hingeY}H${left + DOOR_LEAF_LENGTH}`} stroke="#1e293b" strokeWidth={4} strokeLinecap="round" />
      <path
        d={`M${left} ${hingeY + DOOR_LEAF_LENGTH}A${DOOR_LEAF_LENGTH} ${DOOR_LEAF_LENGTH} 0 0 0 ${left + DOOR_LEAF_LENGTH} ${hingeY}`}
        fill="none"
        stroke="#64748b"
        strokeWidth={1.4}
        strokeDasharray="4 4"
      />

      <rect x={left + 70} y={top + 40} width={120} height={38} rx={4} fill="#e2e8f0" stroke="#475569" strokeWidth={1.8} />

      {[0, 1, 2].map((monitorIndex) => (
        <rect key={monitorIndex} x={left + 78 + monitorIndex * 36} y={top + 46} width={28} height={14} rx={2} fill="#0f172a" />
      ))}

      <circle cx={left + 130} cy={top + 98} r={11} fill="#cbd5e1" stroke="#475569" strokeWidth={1.6} />

      <rect x={right - 62} y={top + 22} width={38} height={82} rx={4} fill="#1e293b" />
      {[0, 1, 2, 3, 4].map((slotIndex) => (
        <path key={slotIndex} d={`M${right - 56} ${top + 32 + slotIndex * 14}h26`} stroke="#38bdf8" strokeWidth={2.4} strokeLinecap="round" />
      ))}
    </g>
  );
}
