import { cn } from "@/shared/lib/utils";
import type { Zone } from "@/types";

import { ZONE_TONE_COLORS, type ZoneTone } from "../../lib";

interface ZoneLabelButtonProps {
  zone: Zone;
  tone: ZoneTone;
  completedCount: number;
  itemCount: number;
  isSelected: boolean;
  onSelect: (zoneId: string) => void;
}

export function ZoneLabelButton({
  zone,
  tone,
  completedCount,
  itemCount,
  isSelected,
  onSelect,
}: ZoneLabelButtonProps) {
  const color = ZONE_TONE_COLORS[tone];

  return (
    <button
      type="button"
      onClick={() => onSelect(zone.id)}
      aria-pressed={isSelected}
      aria-label={`${zone.name}: ${completedCount} de ${itemCount} partidas cumplidas`}
      className={cn(
        "flex items-center gap-1.5 whitespace-nowrap rounded-full border-2 px-2.5 py-0.5 text-xs font-semibold shadow-card outline-none transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
        isSelected ? "bg-slate-900 text-white" : "bg-white text-slate-900",
      )}
      style={{ borderColor: color }}
    >
      <span aria-hidden className="h-2 w-2 rounded-full" style={{ backgroundColor: color }} />
      {zone.name}
    </button>
  );
}
