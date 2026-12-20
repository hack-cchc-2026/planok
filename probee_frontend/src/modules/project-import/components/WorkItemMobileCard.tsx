import { cn } from "@/shared/lib/utils";
import { DatePicker } from "@/shared/ui/date-picker";
import { ChevronUpDownIcon } from "@/shared/ui/icons";
import { formatLevel } from "@/shared/lib/work-item-filters";
import type { ImportWorkItem, WorkItemKind } from "@/types";

import { percentToBasisPoints } from "../lib/import-work-items";
import { ModelOriginBadge } from "./ModelOriginBadge";
import { INPUT_CLASS } from "./styles";

const KIND_LABELS: Record<WorkItemKind, string> = { pago: "Pago", control: "Control" };

const FIELD_LABEL_CLASS = "text-sm font-medium text-content-muted";

interface WorkItemMobileCardProps {
  item: ImportWorkItem;
  onChange: (id: string, changes: Partial<ImportWorkItem>) => void;
}

export function WorkItemMobileCard({ item, onChange }: WorkItemMobileCardProps) {
  const isControl = item.kind === "control";

  return (
    <li
      className={cn(
        "flex min-w-0 flex-col gap-3 rounded-xl border p-4",
        isControl ? "border-line/[0.08] bg-canvas/60" : "border-line/[0.1] bg-surface",
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="tabular rounded-md bg-canvas px-2 py-0.5 text-sm font-medium text-content-muted ring-1 ring-inset ring-line/10">
          {item.edtCode ?? "—"}
        </span>
        <span className="tabular text-sm text-content-muted">
          {item.declaredPct === null ? "Sin avance declarado" : `Declarado ${item.declaredPct} %`}
        </span>
      </div>
      <div className="flex min-w-0 flex-col gap-1.5">
        <input
          aria-label={`Nombre de ${item.edtCode ?? item.id}`}
          value={item.name}
          maxLength={200}
          onChange={(event) => onChange(item.id, { name: event.target.value })}
          className={cn(INPUT_CLASS, "font-medium")}
        />
        {(item.chapter || item.readByModel) && (
          <p className="flex min-w-0 flex-wrap items-center gap-1.5 text-sm text-content-faint">
            {item.readByModel && <ModelOriginBadge page={item.page} source={item.source} />}
            {item.chapter && <span className="min-w-0 truncate">{item.chapter}</span>}
          </p>
        )}
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div className="flex min-w-0 flex-col gap-1">
          <span className={FIELD_LABEL_CLASS}>Tipo</span>
          <div className="relative">
            <select
              aria-label={`Tipo de ${item.name}`}
              value={item.kind}
              onChange={(event) => onChange(item.id, { kind: event.target.value as WorkItemKind })}
              className={cn(INPUT_CLASS, "appearance-none pr-9")}
            >
              {Object.entries(KIND_LABELS).map(([kind, label]) => <option key={kind} value={kind}>{label}</option>)}
            </select>
            <ChevronUpDownIcon className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-content-faint" />
          </div>
        </div>
        <div className="flex min-w-0 flex-col gap-1">
          <span className={FIELD_LABEL_CLASS}>Peso (%)</span>
          <input
            aria-label={`Peso de ${item.name}`}
            type="number"
            min={0}
            max={100}
            step={0.01}
            inputMode="decimal"
            disabled={isControl}
            value={item.weightBp / 100}
            onChange={(event) => onChange(item.id, { weightBp: percentToBasisPoints(Number(event.target.value) || 0) })}
            className={cn(INPUT_CLASS, "tabular text-right")}
          />
        </div>
        <div className="col-span-2 flex min-w-0 flex-col gap-1">
          <span className={FIELD_LABEL_CLASS}>Piso</span>
          <input
            aria-label={`Piso de ${item.name}`}
            type="number"
            step={1}
            inputMode="numeric"
            placeholder={formatLevel(null)}
            value={item.level ?? ""}
            onChange={(event) => onChange(item.id, { level: event.target.value === "" ? null : Number(event.target.value) })}
            className={cn(INPUT_CLASS, "tabular")}
          />
        </div>
        <div className="flex min-w-0 flex-col gap-1">
          <span className={FIELD_LABEL_CLASS}>Inicio</span>
          <DatePicker
            label={`Inicio de ${item.name}`}
            value={item.plannedStart ?? ""}
            onChange={(iso) => onChange(item.id, { plannedStart: iso || null })}
            className={cn(INPUT_CLASS, "px-2.5 [&>svg]:hidden")}
          />
        </div>
        <div className="flex min-w-0 flex-col gap-1">
          <span className={FIELD_LABEL_CLASS}>Término</span>
          <DatePicker
            label={`Término de ${item.name}`}
            required
            value={item.plannedDate}
            onChange={(iso) => iso && onChange(item.id, { plannedDate: iso })}
            className={cn(INPUT_CLASS, "px-2.5 [&>svg]:hidden")}
          />
        </div>
      </div>
    </li>
  );
}
