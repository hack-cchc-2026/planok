import type { Zone } from "@/types";

interface ZoneFilterProps {
  zones: Zone[];
  selectedZoneId: string | null;
  onChange: (zoneId: string | null) => void;
}

export function ZoneFilter({ zones, selectedZoneId, onChange }: ZoneFilterProps) {
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor="zone-filter" className="text-base font-medium text-gray-900">
        Recinto
      </label>

      <select
        id="zone-filter"
        value={selectedZoneId ?? ""}
        onChange={(event) => onChange(event.target.value || null)}
        className="min-h-12 rounded-lg border border-gray-400 bg-white px-4 text-base"
      >
        <option value="">Todos los recintos</option>

        {zones.map((zone) => (
          <option key={zone.id} value={zone.id}>
            {zone.name}
          </option>
        ))}
      </select>
    </div>
  );
}
