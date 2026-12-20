import type { ProposedZone } from "@/types";

interface ProposedZoneOverlayProps {
  zone: ProposedZone;
}

export function ProposedZoneOverlay({ zone }: ProposedZoneOverlayProps) {
  const { left, top, width, height } = zone.floorPlan;

  return (
    <div
      aria-hidden
      className="pointer-events-none absolute flex items-start rounded-md border-2 border-dashed border-slate-400/80 bg-slate-400/10 p-1"
      style={{ left: `${left}%`, top: `${top}%`, width: `${width}%`, height: `${height}%` }}
    >
      <span className="max-w-full truncate rounded-md bg-slate-500/90 px-1.5 py-0.5 text-sm font-medium text-white shadow-sm">
        {zone.name}
      </span>
    </div>
  );
}
