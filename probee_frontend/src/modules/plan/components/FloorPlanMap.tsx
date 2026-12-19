import type { WorkItemStatus, Zone } from "@/types";

import {
  calculateZoneTone,
  splitZoneName,
  ZONE_TONE_FILLS,
  ZONE_TONE_LABELS,
} from "../lib";

const VIEW_BOX = "0 0 100 88";
const FONT_SIZE = 4.6;
const LINE_HEIGHT = 5.6;

interface FloorPlanMapProps {
  zones: Zone[];
  zoneStatuses: Record<string, WorkItemStatus[]>;
  selectedZoneId: string | null;
  onSelectZone: (zoneId: string) => void;
}

export function FloorPlanMap({
  zones,
  zoneStatuses,
  selectedZoneId,
  onSelectZone,
}: FloorPlanMapProps) {
  return (
    <svg
      viewBox={VIEW_BOX}
      role="group"
      aria-label="Plano del auditorio"
      className="w-full"
    >
      {zones.map((zone) => {
        const tone = calculateZoneTone(zoneStatuses[zone.id] ?? []);
        const colors = ZONE_TONE_FILLS[tone];
        const lines = splitZoneName(zone.name);
        const isSelected = zone.id === selectedZoneId;
        const { left, top, width, height } = zone.floorPlan;
        const firstLineY = top + height / 2 - ((lines.length - 1) * LINE_HEIGHT) / 2;

        return (
          <g
            key={zone.id}
            role="button"
            tabIndex={0}
            aria-pressed={isSelected}
            aria-label={`${zone.name}: ${ZONE_TONE_LABELS[tone]}`}
            onClick={() => onSelectZone(zone.id)}
            onKeyDown={(event) => {
              if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                onSelectZone(zone.id);
              }
            }}
            className="cursor-pointer outline-none focus-visible:[&>rect]:stroke-[1.6]"
          >
            <rect
              x={left}
              y={top}
              width={width}
              height={height}
              rx={1.5}
              fill={colors.fill}
              stroke={colors.stroke}
              strokeWidth={isSelected ? 1.6 : 0.6}
            />

            <text
              textAnchor="middle"
              fontSize={FONT_SIZE}
              fill="#111827"
              fontWeight={isSelected ? 700 : 500}
            >
              {lines.map((line, index) => (
                <tspan
                  key={line}
                  x={left + width / 2}
                  y={firstLineY + index * LINE_HEIGHT + FONT_SIZE / 3}
                >
                  {line}
                </tspan>
              ))}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
