import type { Zone } from "@/types";

import { ZONE_TONE_COLORS, ZONE_TONE_LABELS, type ZoneTone } from "../../lib";

interface ZoneOverlayProps {
  zone: Zone;
  tone: ZoneTone;
  itemCount: number;
  completedCount: number;
  isSelected: boolean;
  onSelect: (zoneId: string) => void;
}

const LABEL_FONT_SIZE = 16;
const LABEL_HEIGHT = 30;
const CHARACTER_WIDTH = 8.6;

export function ZoneOverlay({
  zone,
  tone,
  itemCount,
  completedCount,
  isSelected,
  onSelect,
}: ZoneOverlayProps) {
  const { left, top, width, height } = zone.floorPlan;
  const color = ZONE_TONE_COLORS[tone];
  const countText = `${completedCount}/${itemCount}`;
  const labelWidth = 48 + (zone.name.length + countText.length) * CHARACTER_WIDTH;

  return (
    <g
      role="button"
      tabIndex={0}
      aria-pressed={isSelected}
      aria-label={`${zone.name}: ${ZONE_TONE_LABELS[tone]}. ${completedCount} de ${itemCount} partidas cumplidas`}
      onClick={() => onSelect(zone.id)}
      onKeyDown={(event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          onSelect(zone.id);
        }
      }}
      className="cursor-pointer outline-none"
    >
      <rect
        x={left}
        y={top}
        width={width}
        height={height}
        rx={6}
        fill={color}
        fillOpacity={isSelected ? 0.2 : 0.1}
        stroke={color}
        strokeWidth={isSelected ? 3.5 : 1.6}
        strokeOpacity={isSelected ? 1 : 0.55}
        strokeDasharray={isSelected ? undefined : "10 6"}
        filter={isSelected ? "url(#plan-glow)" : undefined}
        className="transition-[fill-opacity,stroke-width] duration-200 hover:[fill-opacity:0.18]"
      />

      {tone === "red" && (
        <rect x={left} y={top} width={width} height={height} rx={6} fill="url(#plan-late)" pointerEvents="none" />
      )}

      <g transform={`translate(${left + 12} ${top + 12})`} pointerEvents="none">
        <rect width={labelWidth} height={LABEL_HEIGHT} rx={LABEL_HEIGHT / 2} fill="#ffffff" stroke={color} strokeWidth={1.6} />
        <circle cx={16} cy={LABEL_HEIGHT / 2} r={5} fill={color} />
        <text x={28} y={LABEL_HEIGHT / 2 + 5.5} fontSize={LABEL_FONT_SIZE} fontWeight={650} fill="#0f172a">
          {zone.name}
        </text>
        <text
          x={labelWidth - 14}
          y={LABEL_HEIGHT / 2 + 5.5}
          fontSize={LABEL_FONT_SIZE - 2}
          fontWeight={600}
          fill="#475569"
          textAnchor="end"
        >
          {countText}
        </text>
      </g>
    </g>
  );
}
