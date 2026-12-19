import type { FloorPlan } from "@/types";

interface AccessDetailsProps {
  rect: FloorPlan;
}

const DOOR_LEFT = 400;
const DOOR_RIGHT = 600;
const DOOR_Y = 664;
const LEAF_LENGTH = 100;

export function AccessDetails({ rect }: AccessDetailsProps) {
  const { left, top, width } = rect;
  const centerX = left + width / 2;

  return (
    <g>
      <rect x={DOOR_LEFT + 40} y={DOOR_Y - 52} width={120} height={34} rx={4} fill="url(#plan-mat)" stroke="#94a3b8" strokeWidth={1.4} />

      <path d={`M${DOOR_LEFT} ${DOOR_Y}V${DOOR_Y - LEAF_LENGTH}M${DOOR_RIGHT} ${DOOR_Y}V${DOOR_Y - LEAF_LENGTH}`} stroke="#1e293b" strokeWidth={4} strokeLinecap="round" />
      <path d={`M${centerX} ${DOOR_Y}A${LEAF_LENGTH} ${LEAF_LENGTH} 0 0 0 ${DOOR_LEFT} ${DOOR_Y - LEAF_LENGTH}M${centerX} ${DOOR_Y}A${LEAF_LENGTH} ${LEAF_LENGTH} 0 0 1 ${DOOR_RIGHT} ${DOOR_Y - LEAF_LENGTH}`} fill="none" stroke="#64748b" strokeWidth={1.4} strokeDasharray="4 4" />

      <g transform={`translate(${left + 200} ${top + 30})`}>
        <rect x={-52} y={-15} width={104} height={30} rx={6} fill="#0f172a" />
        <path d="M-42 0h20M-28 -7l7 7l-7 7" fill="none" stroke="#fff" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round" />
        <text x={12} y={5} fontSize={12} fontWeight={600} fill="#fff" textAnchor="middle">
          INGRESO
        </text>
      </g>
    </g>
  );
}
