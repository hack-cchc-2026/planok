import type { FloorPlan } from "@/types";

interface ExitsDetailsProps {
  rect: FloorPlan;
}

const WALL_X = 60;
const DOOR_LEAF_LENGTH = 44;

export function ExitsDetails({ rect }: ExitsDetailsProps) {
  const { left, top, width, height } = rect;
  const right = left + width;
  const hingeY = top + 36;

  return (
    <g>
      <path d={`M${WALL_X} ${hingeY}V${hingeY + DOOR_LEAF_LENGTH}`} stroke="#fbfdff" strokeWidth={12} />
      <path d={`M${WALL_X} ${hingeY}H${WALL_X - DOOR_LEAF_LENGTH}`} stroke="#1e293b" strokeWidth={4} strokeLinecap="round" />
      <path
        d={`M${WALL_X} ${hingeY + DOOR_LEAF_LENGTH}A${DOOR_LEAF_LENGTH} ${DOOR_LEAF_LENGTH} 0 0 1 ${WALL_X - DOOR_LEAF_LENGTH} ${hingeY}`}
        fill="none"
        stroke="#64748b"
        strokeWidth={1.4}
        strokeDasharray="4 4"
      />
      <path d={`M${WALL_X + 14} ${hingeY + 22}H${WALL_X + 34}`} stroke="#1e293b" strokeWidth={3} strokeLinecap="round" />

      <g transform={`translate(${left + 26} ${top + 88})`}>
        <rect width={74} height={26} rx={5} fill="#15803d" />
        <path d="M10 13h22M24 7l8 6l-8 6" fill="none" stroke="#fff" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round" />
        <text x={53} y={18} fontSize={12} fontWeight={700} fill="#fff" textAnchor="middle">
          SALIDA
        </text>
      </g>

      <path
        d={`M${right - 30} ${top - 22}C${right - 90} ${top - 6} ${left + 130} ${top - 6} ${left + 20} ${hingeY + 22}`}
        fill="none"
        stroke="#15803d"
        strokeWidth={2.4}
        strokeDasharray="8 7"
        markerEnd="url(#plan-arrow)"
      />

      <g transform={`translate(${right - 44} ${top + height - 30})`}>
        <circle r={13} fill="#fee2e2" stroke="#b91c1c" strokeWidth={2.2} />
        <rect x={-3.5} y={-8} width={7} height={14} rx={2} fill="#b91c1c" />
        <path d="M-3 -8h6M3.5 -6l5 -2" stroke="#b91c1c" strokeWidth={1.6} fill="none" strokeLinecap="round" />
      </g>
    </g>
  );
}
