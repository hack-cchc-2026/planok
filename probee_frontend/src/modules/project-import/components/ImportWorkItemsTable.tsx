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
import { useMediaQuery } from "@/shared/lib/hooks/use-media-query";
import { DatePicker } from "@/shared/ui/date-picker";
import { ChevronUpDownIcon } from "@/shared/ui/icons";

import { percentToBasisPoints, sumPaymentWeights, TOTAL_BASIS_POINTS } from "../lib/import-work-items";
import { ModelOriginBadge } from "./ModelOriginBadge";
import { WorkItemMobileCard } from "./WorkItemMobileCard";
import { CELL_INPUT_CLASS, INPUT_CLASS, LABEL_CLASS } from "./styles";

interface ImportWorkItemsTableProps {
  items: ImportWorkItem[];
  onChange: (id: string, changes: Partial<ImportWorkItem>) => void;
}

const KIND_LABELS: Record<WorkItemKind, string> = { pago: "Pago", control: "Control" };

const HEAD_CELL_CLASS = "sticky top-0 z-10 border-b border-line/[0.08] bg-canvas px-2 py-2.5 text-sm font-medium text-content-muted first:pl-4 last:pr-4";
const CELL_CLASS
  = "flex flex-col gap-1 px-0 py-1 before:text-sm before:font-medium before:text-content-muted before:content-[attr(data-label)] md:table-cell md:px-2 md:py-1.5 md:align-middle md:before:content-none";

export function ImportWorkItemsTable({ items, onChange }: ImportWorkItemsTableProps) {
  const [filters, setFilters] = useState<FloorChapterFilters>(NO_FLOOR_CHAPTER_FILTERS);
  const levels = useMemo(() => listLevels(items), [items]);
  const chapters = useMemo(() => listChapters(items), [items]);
  const visibleItems = filterByFloorAndChapter(items, filters);
  const weightSum = sumPaymentWeights(items);
  const isBalanced = weightSum === TOTAL_BASIS_POINTS;
  const isMobile = useMediaQuery("(max-width: 767px)");

  return (
    <div className="flex min-w-0 flex-col gap-4">
      <div className="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div className="grid grid-cols-2 gap-3 md:flex md:items-end">
          <div className="flex min-w-0 flex-col gap-1.5">
            <label htmlFor="filter-level" className={LABEL_CLASS}>Piso</label>
            <div className="relative">
              <select
                id="filter-level"
                value={filters.level}
                onChange={(event) => setFilters((current) => ({ ...current, level: event.target.value }))}
                className={cn(INPUT_CLASS, "appearance-none pr-9 md:w-44")}
              >
                <option value={ALL_FILTER}>Todos</option>
                <option value={GLOBAL_LEVEL_FILTER}>Todo el proyecto</option>
                {levels.map((level) => <option key={level} value={String(level)}>{formatLevel(level)}</option>)}
              </select>
              <ChevronUpDownIcon className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-content-faint" />
            </div>
          </div>
          <div className="flex min-w-0 flex-col gap-1.5">
            <label htmlFor="filter-chapter" className={LABEL_CLASS}>Capítulo</label>
            <div className="relative">
              <select
                id="filter-chapter"
                value={filters.chapter}
                onChange={(event) => setFilters((current) => ({ ...current, chapter: event.target.value }))}
                className={cn(INPUT_CLASS, "appearance-none truncate pr-9 md:w-64")}
              >
                <option value={ALL_FILTER}>Todos</option>
                {chapters.map((chapter) => <option key={chapter} value={chapter}>{chapter}</option>)}
              </select>
              <ChevronUpDownIcon className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-content-faint" />
            </div>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-sm" aria-live="polite">
          <span className="tabular rounded-full bg-canvas px-3 py-1.5 text-content-muted ring-1 ring-inset ring-line/10">
            {`${visibleItems.length} de ${items.length} partidas`}
          </span>
          <span
            className={cn(
              "tabular flex items-center gap-1.5 rounded-full px-3 py-1.5 font-medium ring-1 ring-inset",
              isBalanced ? "bg-emerald-50 text-emerald-800 ring-emerald-600/20" : "bg-red-50 text-red-700 ring-red-600/20",
            )}
          >
            <span className="font-normal">pesos de pago:</span>
            {formatWeight(weightSum)}
          </span>
        </div>
      </div>
      {isMobile && (
        <ul aria-label="Partidas" className="flex flex-col gap-3">
          {visibleItems.map((item) => <WorkItemMobileCard key={item.id} item={item} onChange={onChange} />)}
        </ul>
      )}
      {!isMobile && (
        <div className="-mx-4 max-h-[70vh] overflow-auto border-y border-line/[0.08] md:mx-0 md:rounded-xl md:border">
          <table className="w-full text-left text-base md:min-w-[1180px] md:table-fixed md:text-sm">
            <colgroup className="hidden md:table-column-group">
              <col className="w-[4.5rem]" />
              <col className="w-[34%]" />
              <col className="w-[5.5rem]" />
              <col className="w-[7.5rem]" />
              <col className="w-[6.5rem]" />
              <col className="w-[9.5rem]" />
              <col className="w-[9.5rem]" />
              <col className="w-[6.5rem]" />
            </colgroup>
            <thead className="hidden md:table-header-group">
              <tr>
                <th scope="col" className={HEAD_CELL_CLASS}>EDT</th>
                <th scope="col" className={HEAD_CELL_CLASS}>Partida</th>
                <th scope="col" className={HEAD_CELL_CLASS}>Piso</th>
                <th scope="col" className={HEAD_CELL_CLASS}>Tipo</th>
                <th scope="col" className={`${HEAD_CELL_CLASS} text-right`}>Peso (%)</th>
                <th scope="col" className={HEAD_CELL_CLASS}>Inicio</th>
                <th scope="col" className={HEAD_CELL_CLASS}>Término</th>
                <th scope="col" className={`${HEAD_CELL_CLASS} text-right`}>Declarado</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line/[0.06]">
              {visibleItems.map((item) => (
                <tr
                  key={item.id}
                  className={cn(
                    "grid grid-cols-2 gap-x-3 gap-y-1 px-4 py-3 transition-colors md:table-row md:p-0 md:hover:bg-hover/[0.025]",
                    item.kind === "control" && "bg-canvas/40",
                  )}
                >
                  <td className="tabular col-span-2 pb-1 text-sm text-content-faint md:table-cell md:py-1.5 md:pl-4 md:pr-2 md:align-middle">
                    {item.edtCode ?? "—"}
                  </td>
                  <td className="col-span-2 flex flex-col md:table-cell md:px-2 md:py-1.5 md:align-middle">
                    <input
                      aria-label={`Nombre de ${item.edtCode ?? item.id}`}
                      value={item.name}
                      maxLength={200}
                      onChange={(event) => onChange(item.id, { name: event.target.value })}
                      className={cn(CELL_INPUT_CLASS, "truncate border-line/[0.1] bg-surface font-medium md:border-transparent md:bg-transparent")}
                    />
                    {(item.chapter || item.readByModel) && (
                      <p className="mt-1 flex min-w-0 items-center gap-1.5 px-2 text-sm text-content-faint">
                        {item.readByModel && <ModelOriginBadge page={item.page} source={item.source} />}
                        {item.chapter && <span className="truncate">{item.chapter}</span>}
                      </p>
                    )}
                  </td>
                  <td data-label="Piso" className={CELL_CLASS}>
                    <input
                      aria-label={`Piso de ${item.name}`}
                      type="number"
                      step={1}
                      inputMode="numeric"
                      placeholder="Todo"
                      title={formatLevel(item.level)}
                      value={item.level ?? ""}
                      onChange={(event) => onChange(item.id, { level: event.target.value === "" ? null : Number(event.target.value) })}
                      className={cn(CELL_INPUT_CLASS, "tabular border-line/[0.1] bg-surface md:border-transparent md:bg-transparent")}
                    />
                  </td>
                  <td data-label="Tipo" className={CELL_CLASS}>
                    <select
                      aria-label={`Tipo de ${item.name}`}
                      value={item.kind}
                      onChange={(event) => onChange(item.id, { kind: event.target.value as WorkItemKind })}
                      className={cn(CELL_INPUT_CLASS, "border-line/[0.1] bg-surface md:border-transparent md:bg-transparent")}
                    >
                      {Object.entries(KIND_LABELS).map(([kind, label]) => <option key={kind} value={kind}>{label}</option>)}
                    </select>
                  </td>
                  <td data-label="Peso (%)" className={CELL_CLASS}>
                    <input
                      aria-label={`Peso de ${item.name}`}
                      type="number"
                      min={0}
                      max={100}
                      step={0.01}
                      inputMode="decimal"
                      disabled={item.kind === "control"}
                      value={item.weightBp / 100}
                      onChange={(event) => onChange(item.id, { weightBp: percentToBasisPoints(Number(event.target.value) || 0) })}
                      className={cn(CELL_INPUT_CLASS, "tabular border-line/[0.1] bg-surface text-right md:border-transparent md:bg-transparent")}
                    />
                  </td>
                  <td data-label="Declarado" className={cn(CELL_CLASS, "tabular justify-center text-content-muted md:hidden")}>
                    {item.declaredPct === null ? "—" : `${item.declaredPct} %`}
                  </td>
                  <td data-label="Inicio" className={CELL_CLASS}>
                    <DatePicker
                      label={`Inicio de ${item.name}`}
                      value={item.plannedStart ?? ""}
                      onChange={(iso) => onChange(item.id, { plannedStart: iso || null })}
                      className={cn(CELL_INPUT_CLASS, "border-line/[0.1] bg-surface md:border-transparent md:bg-transparent")}
                    />
                  </td>
                  <td data-label="Término" className={CELL_CLASS}>
                    <DatePicker
                      label={`Término de ${item.name}`}
                      required
                      value={item.plannedDate}
                      onChange={(iso) => iso && onChange(item.id, { plannedDate: iso })}
                      className={cn(CELL_INPUT_CLASS, "border-line/[0.1] bg-surface md:border-transparent md:bg-transparent")}
                    />
                  </td>
                  <td className="tabular hidden px-2 py-1.5 pr-4 text-right align-middle text-content-muted md:table-cell">
                    {item.declaredPct === null ? "—" : `${item.declaredPct} %`}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
