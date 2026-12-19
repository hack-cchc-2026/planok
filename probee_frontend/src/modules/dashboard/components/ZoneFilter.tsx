import { ChevronDown } from "lucide-react";

import type { Zone } from "@/types";

interface ZoneFilterProps {
  zones: Zone[];
  selectedZoneId: string | null;
  onChange: (zoneId: string | null) => void;
}

export function ZoneFilter({ zones, selectedZoneId, onChange }: ZoneFilterProps) {
  return (
    <div className="relative">
      <label htmlFor="zone-filter" className="sr-only">
        Filtrar por recinto
      </label>

      <select
        id="zone-filter"
        value={selectedZoneId ?? ""}
        onChange={(event) => onChange(event.target.value || null)}
        className="min-h-12 w-full appearance-none rounded-xl border border-line/15 bg-surface py-2 pl-4 pr-10 text-base text-content-strong shadow-button hover:border-line/25 md:min-h-10 md:text-sm"
      >
        <option value="">Todos los recintos</option>

        {zones.map((zone) => (
          <option key={zone.id} value={zone.id}>
            {zone.name}
          </option>
        ))}
      </select>

      <ChevronDown
        className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-content-muted"
        aria-hidden
      />
    </div>
  );
}
