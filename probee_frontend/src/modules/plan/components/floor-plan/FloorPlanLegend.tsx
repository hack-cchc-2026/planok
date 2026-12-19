import { STATUS_TONE_HEX } from "@/shared/lib/constants";

const LEGEND_ITEMS = [
  { label: "Cumplida", color: STATUS_TONE_HEX.success },
  { label: "En revisión u observada", color: STATUS_TONE_HEX.warning },
  { label: "Atrasada", color: STATUS_TONE_HEX.danger },
  { label: "Pendiente", color: STATUS_TONE_HEX.neutral },
] as const;

export function FloorPlanLegend() {
  return (
    <ul className="flex flex-wrap gap-x-4 gap-y-1.5 text-sm text-content md:text-xs">
      {LEGEND_ITEMS.map((item) => (
        <li key={item.label} className="flex items-center gap-1.5">
          <span
            aria-hidden
            className="h-2.5 w-2.5 rounded-full"
            style={{ backgroundColor: item.color }}
          />
          {item.label}
        </li>
      ))}
    </ul>
  );
}
