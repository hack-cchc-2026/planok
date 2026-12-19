import type { Zone } from "@/types";

import { ZONE_TONE_COLORS, ZONE_TONE_LABELS } from "../../lib";
import type { ZoneFloorSummary } from "../../lib/sheets";

interface SheetZoneButtonProps {
  zone: Zone;
  summary: ZoneFloorSummary;
  isSelected: boolean;
  onSelect: (zoneId: string) => void;
}

export function SheetZoneButton({ zone, summary, isSelected, onSelect }: SheetZoneButtonProps) {
  const { left, top, width, height } = zone.floorPlan;
  const color = ZONE_TONE_COLORS[summary.tone];

  return (
    <button
      type="button"
      aria-pressed={isSelected}
      aria-label={`${zone.name}: ${ZONE_TONE_LABELS[summary.tone]}. ${summary.completedCount} de ${summary.itemCount} partidas cumplidas`}
      onClick={() => onSelect(zone.id)}
      className="absolute flex items-start justify-start rounded-md p-1 text-left outline-none transition-[background-color,border-width] focus-visible:ring-2 focus-visible:ring-accent"
      style={{
        left: `${left}%`,
        top: `${top}%`,
        width: `${width}%`,
        height: `${height}%`,
        border: `${isSelected ? 3 : 2}px ${isSelected ? "solid" : "dashed"} ${color}`,
        backgroundColor: `${color}${isSelected ? "33" : "1a"}`,
      }}
    >
      <span
        className="max-w-full truncate rounded-md px-1.5 py-0.5 text-xs font-semibold text-white shadow-sm"
        style={{ backgroundColor: color }}
      >
        {`${zone.name} · ${summary.completedCount}/${summary.itemCount}`}
      </span>
    </button>
  );
}
