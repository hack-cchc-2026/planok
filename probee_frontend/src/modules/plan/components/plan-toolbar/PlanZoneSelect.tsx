import { ChevronUpDownIcon } from "@/shared/ui/icons";
import type { Zone } from "@/types";

interface PlanZoneSelectProps {
  zones: Zone[];
  selectedZoneId: string | null;
  onChange: (zoneId: string | null) => void;
}

export function PlanZoneSelect({ zones, selectedZoneId, onChange }: PlanZoneSelectProps) {
  return (
    <div className="relative min-w-0 flex-1 sm:flex-none">
      <select
        value={selectedZoneId ?? ""}
        onChange={(event) => onChange(event.target.value || null)}
        aria-label="Recinto"
        className="h-11 w-full appearance-none rounded-full border border-line/15 bg-elevated pl-4 pr-10 text-sm text-content-strong shadow-sm outline-none transition-colors duration-150 hover:border-line/25 focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 sm:min-w-[12rem] sm:max-w-[16rem]"
      >
        <option value="">Todos los recintos</option>

        {zones.map((zone) => (
          <option key={zone.id} value={zone.id}>
            {zone.name}
          </option>
        ))}
      </select>

      <ChevronUpDownIcon className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-content-faint" />
    </div>
  );
}
