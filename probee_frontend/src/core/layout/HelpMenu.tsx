import {
  STATUS_TONE_HEX,
  WORK_ITEM_STATUS_LABELS,
  WORK_ITEM_STATUS_TONES,
} from "@/shared/lib/constants";
import type { WorkItemStatus } from "@/types";

const STATUS_HELP: Array<{ status: WorkItemStatus; description: string }> = [
  { status: "cumplida", description: "Tiene evidencia verificada que cumple." },
  { status: "en_revision", description: "Hay evidencia esperando revisión." },
  { status: "observada", description: "La evidencia cumple solo parte de los criterios." },
  { status: "atrasada", description: "Pasó su fecha del plan y no está cumplida. Puede estar además en revisión u observada." },
  { status: "pendiente", description: "Aún no vence su fecha del plan." },
];

export function HelpMenu() {
  return (
    <div className="flex flex-col">
      <div className="px-2.5 pb-2 pt-1.5">
        <p className="text-sm font-semibold text-content-strong">Cómo leer el avance</p>
      </div>

      <div className="-mx-1.5 h-px bg-line/[0.08]" />

      <ul className="flex flex-col gap-0.5 py-1.5">
        {STATUS_HELP.map((entry) => (
          <li key={entry.status} className="flex items-start gap-3 rounded-lg px-2.5 py-2">
            <span
              aria-hidden
              className="mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full"
              style={{ backgroundColor: STATUS_TONE_HEX[WORK_ITEM_STATUS_TONES[entry.status]] }}
            />

            <div className="flex flex-col">
              <p className="text-sm font-medium text-content-strong">
                {WORK_ITEM_STATUS_LABELS[entry.status]}
              </p>
              <p className="text-xs text-content-muted">{entry.description}</p>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
