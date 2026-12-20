"use client";

import { useMemo, useState } from "react";

import { formatWeight } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";
import type { ImportWorkItem, WorkItemKind } from "@/types";

import {
  ALL_FILTER,
  filterByFloorAndChapter,
  formatLevel,
  GLOBAL_LEVEL_FILTER,
  listChapters,
  listLevels,
  NO_FLOOR_CHAPTER_FILTERS,
  type FloorChapterFilters,
} from "@/shared/lib/work-item-filters";

import { percentToBasisPoints, sumPaymentWeights, TOTAL_BASIS_POINTS } from "../lib/import-work-items";
import { ModelOriginBadge } from "./ModelOriginBadge";
import { CELL_INPUT_CLASS, LABEL_CLASS } from "./styles";

interface ImportWorkItemsTableProps {
  items: ImportWorkItem[];
  onChange: (id: string, changes: Partial<ImportWorkItem>) => void;
}

const KIND_LABELS: Record<WorkItemKind, string> = { pago: "Pago", control: "Control" };

export function ImportWorkItemsTable({ items, onChange }: ImportWorkItemsTableProps) {
  const [filters, setFilters] = useState<FloorChapterFilters>(NO_FLOOR_CHAPTER_FILTERS);
  const levels = useMemo(() => listLevels(items), [items]);
  const chapters = useMemo(() => listChapters(items), [items]);
  const visibleItems = filterByFloorAndChapter(items, filters);
  const weightSum = sumPaymentWeights(items);

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-end gap-4">
        <div className="flex flex-col gap-1.5">
          <label htmlFor="filter-level" className={LABEL_CLASS}>Piso</label>
          <select
            id="filter-level"
            value={filters.level}
            onChange={(event) => setFilters((current) => ({ ...current, level: event.target.value }))}
            className={cn(CELL_INPUT_CLASS, "h-11 min-w-40")}
          >
            <option value={ALL_FILTER}>Todos</option>
            <option value={GLOBAL_LEVEL_FILTER}>Todo el proyecto</option>
            {levels.map((level) => <option key={level} value={String(level)}>{formatLevel(level)}</option>)}
          </select>
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor="filter-chapter" className={LABEL_CLASS}>Capítulo</label>
          <select
            id="filter-chapter"
            value={filters.chapter}
            onChange={(event) => setFilters((current) => ({ ...current, chapter: event.target.value }))}
            className={cn(CELL_INPUT_CLASS, "h-11 min-w-56")}
          >
            <option value={ALL_FILTER}>Todos</option>
            {chapters.map((chapter) => <option key={chapter} value={chapter}>{chapter}</option>)}
          </select>
        </div>
        <p className="ml-auto text-sm" aria-live="polite">
          <span className="text-content-muted">{`${visibleItems.length} de ${items.length} partidas · pesos de pago: `}</span>
          <span className={cn("tabular font-semibold", weightSum === TOTAL_BASIS_POINTS ? "text-emerald-700" : "text-red-700")}>
            {formatWeight(weightSum)}
          </span>
        </p>
      </div>

      <div className="overflow-x-auto rounded-xl border border-line/10">
        <table className="w-full min-w-[1100px] text-left text-sm">
          <thead className="bg-canvas text-content-muted">
            <tr>
              <th className="px-2 py-2 font-medium">EDT</th>
              <th className="px-2 py-2 font-medium">Partida</th>
              <th className="px-2 py-2 font-medium">Piso</th>
              <th className="px-2 py-2 font-medium">Tipo</th>
              <th className="px-2 py-2 text-right font-medium">Peso (%)</th>
              <th className="px-2 py-2 font-medium">Inicio</th>
              <th className="px-2 py-2 font-medium">Término</th>
              <th className="px-2 py-2 text-right font-medium">Declarado</th>
            </tr>
          </thead>
          <tbody>
            {visibleItems.map((item) => (
              <tr key={item.id} className="border-t border-line/[0.06] align-top">
                <td className="tabular px-2 py-1.5 text-content-muted">{item.edtCode ?? "—"}</td>
                <td className="min-w-64 px-2 py-1.5">
                  <input
                    aria-label={`Nombre de ${item.edtCode ?? item.id}`}
                    value={item.name}
                    maxLength={200}
                    onChange={(event) => onChange(item.id, { name: event.target.value })}
                    className={cn(CELL_INPUT_CLASS, "min-w-64")}
                  />
                  {(item.chapter || item.readByModel) && (
                    <p className="mt-0.5 flex min-w-0 items-center gap-1.5 text-xs text-content-muted">
                      {item.readByModel && <ModelOriginBadge page={item.page} source={item.source} />}
                      {item.chapter && <span className="truncate">{item.chapter}</span>}
                    </p>
                  )}
                </td>
                <td className="w-28 px-2 py-1.5">
                  <input
                    aria-label={`Piso de ${item.name}`}
                    type="number"
                    step={1}
                    placeholder="Todo"
                    title={formatLevel(item.level)}
                    value={item.level ?? ""}
                    onChange={(event) => onChange(item.id, { level: event.target.value === "" ? null : Number(event.target.value) })}
                    className={cn(CELL_INPUT_CLASS, "min-w-20")}
                  />
                </td>
                <td className="w-28 px-2 py-1.5">
                  <select
                    aria-label={`Tipo de ${item.name}`}
                    value={item.kind}
                    onChange={(event) => onChange(item.id, { kind: event.target.value as WorkItemKind })}
                    className={cn(CELL_INPUT_CLASS, "min-w-28")}
                  >
                    {Object.entries(KIND_LABELS).map(([kind, label]) => <option key={kind} value={kind}>{label}</option>)}
                  </select>
                </td>
                <td className="w-28 px-2 py-1.5">
                  <input
                    aria-label={`Peso de ${item.name}`}
                    type="number"
                    min={0}
                    max={100}
                    step={0.01}
                    disabled={item.kind === "control"}
                    value={item.weightBp / 100}
                    onChange={(event) => onChange(item.id, { weightBp: percentToBasisPoints(Number(event.target.value) || 0) })}
                    className={cn(CELL_INPUT_CLASS, "min-w-24 text-right disabled:opacity-60")}
                  />
                </td>
                <td className="w-40 px-2 py-1.5">
                  <input
                    aria-label={`Inicio de ${item.name}`}
                    type="date"
                    value={item.plannedStart ?? ""}
                    onChange={(event) => onChange(item.id, { plannedStart: event.target.value || null })}
                    className={cn(CELL_INPUT_CLASS, "min-w-36")}
                  />
                </td>
                <td className="w-40 px-2 py-1.5">
                  <input
                    aria-label={`Término de ${item.name}`}
                    type="date"
                    required
                    value={item.plannedDate}
                    onChange={(event) => event.target.value && onChange(item.id, { plannedDate: event.target.value })}
                    className={cn(CELL_INPUT_CLASS, "min-w-36")}
                  />
                </td>
                <td className="tabular px-2 py-1.5 text-right text-content-muted">
                  {item.declaredPct === null ? "—" : `${item.declaredPct} %`}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
