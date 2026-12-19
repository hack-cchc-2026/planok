import type { FloorPlan } from "@/types";

import { buildSeatLayout, SEAT_HEIGHT, SEAT_WIDTH } from "../../lib";

interface StallsDetailsProps {
  rect: FloorPlan;
}

const LUMINAIRE_COUNT = 8;

export function StallsDetails({ rect }: StallsDetailsProps) {
  const { left, top, width, height } = rect;
  const right = left + width;
  const layout = buildSeatLayout(rect);
  const [firstAisleX = 0, secondAisleX = 0] = layout.aisleLineXs;

  return (
    <g>
      <rect x={left} y={top} width={width} height={height} fill="url(#plan-carpet)" />

      <path
        d={`M${firstAisleX} ${layout.aisleLineTop}v${layout.aisleLineHeight}M${secondAisleX} ${layout.aisleLineTop}v${layout.aisleLineHeight}`}
        stroke="#c7d2ea"
        strokeWidth={2}
        strokeDasharray="3 6"
      />

      {layout.rowLabels.map((row) => (
        <g key={row.label}>
          <text x={layout.leftLabelX} y={row.y} fontSize={14} fontWeight={600} fill="#64748b" textAnchor="middle">
            {row.label}
          </text>
          <text x={layout.rightLabelX} y={row.y} fontSize={14} fontWeight={600} fill="#64748b" textAnchor="middle">
            {row.label}
          </text>
        </g>
      ))}

      {layout.seats.map((seat) => (
        <rect
          key={`${seat.x}-${seat.y}`}
          x={seat.x}
          y={seat.y}
          width={SEAT_WIDTH}
          height={SEAT_HEIGHT}
          rx={5}
          fill="#cbd5f1"
          stroke="#8da0cf"
          strokeWidth={1.2}
        />
      ))}

      {Array.from({ length: LUMINAIRE_COUNT }, (_, index) => {
        const lightX = left + 70 + index * ((width - 140 - 54) / (LUMINAIRE_COUNT - 1));

        return (
          <rect key={lightX} x={lightX} y={top + 16} width={54} height={9} rx={4.5} fill="#fffbe6" stroke="#b45309" strokeWidth={1.4} strokeDasharray="4 3" />
        );
      })}

      {[left + 34, right - 62].map((diffuserX) =>
        [top + 90, top + 200].map((diffuserY) => (
          <g key={`${diffuserX}-${diffuserY}`}>
            <rect x={diffuserX} y={diffuserY} width={28} height={28} rx={3} fill="#fff" stroke="#0e7490" strokeWidth={1.6} />
            <path d={`M${diffuserX + 5} ${diffuserY + 9}h18M${diffuserX + 5} ${diffuserY + 14}h18M${diffuserX + 5} ${diffuserY + 19}h18`} stroke="#0e7490" strokeWidth={1.4} />
          </g>
        )),
      )}

      <path d={`M${left + 10} ${top + height - 26}h${width - 20}`} stroke="#94a3b8" strokeWidth={1.4} strokeDasharray="2 6" />
    </g>
  );
}
