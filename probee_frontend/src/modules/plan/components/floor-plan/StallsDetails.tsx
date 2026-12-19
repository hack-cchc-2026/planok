import type { FloorPlan } from "@/types";

interface StallsDetailsProps {
  rect: FloorPlan;
}

const ROW_LABELS = ["A", "B", "C", "D", "E", "F"] as const;
const SEAT_BLOCKS = [7, 8, 7] as const;
const SEAT_WIDTH = 20;
const SEAT_GAP = 5;
const AISLE_WIDTH = 52;
const ROW_SPACING = 36;
const ARC_DEPTH = 16;

export function StallsDetails({ rect }: StallsDetailsProps) {
  const { left, top, width, height } = rect;
  const right = left + width;
  const centerX = left + width / 2;

  const blockWidths = SEAT_BLOCKS.map((count) => count * (SEAT_WIDTH + SEAT_GAP) - SEAT_GAP);
  const totalWidth = blockWidths.reduce((sum, blockWidth) => sum + blockWidth, 0) + AISLE_WIDTH * 2;
  const startX = centerX - totalWidth / 2;
  const firstRowY = top + 66;

  const blockStarts = [
    startX,
    startX + blockWidths[0]! + AISLE_WIDTH,
    startX + blockWidths[0]! + blockWidths[1]! + AISLE_WIDTH * 2,
  ];

  return (
    <g>
      <rect x={left} y={top} width={width} height={height} fill="url(#plan-carpet)" />

      <path d={`M${blockStarts[0]! + blockWidths[0]! + 8} ${firstRowY - 18}v${ROW_SPACING * 6 + 4}M${blockStarts[1]! + blockWidths[1]! + 8} ${firstRowY - 18}v${ROW_SPACING * 6 + 4}`} stroke="#c7d2ea" strokeWidth={2} strokeDasharray="3 6" />

      {ROW_LABELS.map((rowLabel, rowIndex) => (
        <g key={rowLabel}>
          <text x={startX - 28} y={firstRowY + rowIndex * ROW_SPACING + 14} fontSize={14} fontWeight={600} fill="#64748b" textAnchor="middle">
            {rowLabel}
          </text>
          <text x={startX + totalWidth + 28} y={firstRowY + rowIndex * ROW_SPACING + 14} fontSize={14} fontWeight={600} fill="#64748b" textAnchor="middle">
            {rowLabel}
          </text>

          {SEAT_BLOCKS.map((seatCount, blockIndex) =>
            Array.from({ length: seatCount }, (_, seatIndex) => {
              const seatX = blockStarts[blockIndex]! + seatIndex * (SEAT_WIDTH + SEAT_GAP);
              const distanceFromCenter = (seatX + SEAT_WIDTH / 2 - centerX) / (totalWidth / 2);
              const seatY = firstRowY + rowIndex * ROW_SPACING + ARC_DEPTH * distanceFromCenter ** 2;

              return (
                <rect
                  key={`${blockIndex}-${seatIndex}`}
                  x={seatX}
                  y={seatY}
                  width={SEAT_WIDTH}
                  height={18}
                  rx={5}
                  fill="#cbd5f1"
                  stroke="#8da0cf"
                  strokeWidth={1.2}
                />
              );
            }),
          )}
        </g>
      ))}

      {Array.from({ length: 8 }, (_, index) => {
        const lightX = left + 70 + index * ((width - 140 - 54) / 7);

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
