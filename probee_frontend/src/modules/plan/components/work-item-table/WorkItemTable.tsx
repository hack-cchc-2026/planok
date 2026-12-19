"use client";

import { useMemo, useState } from "react";

import { formatShortDate, formatWeight } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";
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
import { Card, CardHeader, StatusChip } from "@/shared/ui";
import type { WorkItem, WorkItemStatus, WorkItemStatusNote } from "@/types";

const SELECT_CLASS
  = "h-11 min-w-40 rounded-xl border border-line/15 bg-surface px-3 text-base text-content-strong outline-none focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 md:text-sm";

interface WorkItemTableProps {
  workItems: WorkItem[];
  statuses: Record<string, WorkItemStatus>;
  statusNotes: Record<string, WorkItemStatusNote[]>;
  onOpen: (workItemId: string) => void;
}

/** Partidas en tabla, para proyectos sin plano dibujado: 100 partidas no caben como pines. Muestra pesos, nunca montos. */
export function WorkItemTable({ workItems, statuses, statusNotes, onOpen }: WorkItemTableProps) {
  const [filters, setFilters] = useState<FloorChapterFilters>(NO_FLOOR_CHAPTER_FILTERS);
  const levels = useMemo(() => listLevels(workItems), [workItems]);
  const chapters = useMemo(() => listChapters(workItems), [workItems]);
  const visibleItems = filterByFloorAndChapter(workItems, filters);

  return (
    <div className="flex min-w-0 shrink-0 flex-col pb-[calc(6rem+env(safe-area-inset-bottom))] md:pb-6">
      <Card className="min-w-0">
        <CardHeader
          title="Partidas"
          description={`${visibleItems.length} de ${workItems.length} partidas. Este proyecto aún no tiene plano dibujado.`}
        />

        <div className="flex flex-col gap-4 p-3 pt-2 md:p-4 md:pt-2">
          <div className="flex flex-wrap gap-4">
            <label className="flex flex-col gap-1.5 text-sm font-semibold text-content-strong">
              Piso
              <select
                value={filters.level}
                onChange={(event) => setFilters((current) => ({ ...current, level: event.target.value }))}
                className={SELECT_CLASS}
              >
                <option value={ALL_FILTER}>Todos</option>
                <option value={GLOBAL_LEVEL_FILTER}>Todo el proyecto</option>
                {levels.map((level) => <option key={level} value={String(level)}>{formatLevel(level)}</option>)}
              </select>
            </label>
            <label className="flex flex-col gap-1.5 text-sm font-semibold text-content-strong">
              Capítulo
              <select
                value={filters.chapter}
                onChange={(event) => setFilters((current) => ({ ...current, chapter: event.target.value }))}
                className={cn(SELECT_CLASS, "min-w-56")}
              >
                <option value={ALL_FILTER}>Todos</option>
                {chapters.map((chapter) => <option key={chapter} value={chapter}>{chapter}</option>)}
              </select>
            </label>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] text-left text-sm">
              <thead className="text-content-muted">
                <tr>
                  <th className="py-2 pr-3 font-medium">EDT</th>
                  <th className="py-2 pr-3 font-medium">Partida</th>
                  <th className="py-2 pr-3 font-medium">Piso</th>
                  <th className="py-2 pr-3 text-right font-medium">Peso</th>
                  <th className="py-2 pr-3 font-medium">Término</th>
                  <th className="py-2 pr-3 text-right font-medium">Declarado</th>
                  <th className="py-2 font-medium">Estado</th>
                </tr>
              </thead>
              <tbody>
                {visibleItems.map((workItem) => (
                  <tr key={workItem.id} className="border-t border-line/[0.06]">
                    <td className="tabular py-2 pr-3 text-content-muted">{workItem.edtCode ?? "—"}</td>
                    <td className="py-2 pr-3">
                      <button
                        type="button"
                        onClick={() => onOpen(workItem.id)}
                        className="text-left font-medium text-content-strong hover:text-brand-700 hover:underline"
                      >
                        {workItem.name}
                      </button>
                      {workItem.chapter && <p className="text-xs text-content-muted">{workItem.chapter}</p>}
                    </td>
                    <td className="py-2 pr-3">{formatLevel(workItem.level)}</td>
                    <td className="tabular py-2 pr-3 text-right">
                      {workItem.kind === "control" ? "Control" : formatWeight(workItem.weightBp)}
                    </td>
                    <td className="py-2 pr-3">{formatShortDate(workItem.plannedDate)}</td>
                    <td className="tabular py-2 pr-3 text-right">
                      {workItem.declaredPct === null || workItem.declaredPct === undefined ? "—" : `${workItem.declaredPct} %`}
                    </td>
                    <td className="py-2">
                      <StatusChip status={statuses[workItem.id] ?? "pendiente"} notes={statusNotes[workItem.id]} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </Card>
    </div>
  );
}
