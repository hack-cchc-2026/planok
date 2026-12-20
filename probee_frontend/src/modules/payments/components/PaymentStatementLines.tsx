"use client";

import Link from "next/link";
import { Fragment, useMemo, useState } from "react";

import { formatDecimal } from "@/shared/lib/format";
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
import { Card } from "@/shared/ui";
import type { PaymentStatement } from "@/types";

import { formatAmount, groupLinesByChapter } from "../lib";
import { DeclaredProgressInput } from "./DeclaredProgressInput";

interface PaymentStatementLinesProps {
  statement: PaymentStatement;
  canEditDeclared: boolean;
}

const HEADERS = ["EDT", "Partida", "Contratado", "Declarado", "Verificado", "Por verificar", "Acumulado", "Anterior", "Este período", "Respaldo"];
const CELL = "tabular px-2 py-1.5 text-right print:px-1 print:py-0.5";
const SELECT = "h-10 rounded-lg border border-line/20 bg-surface px-2 text-sm text-content-strong";

export function PaymentStatementLines({ statement, canEditDeclared }: PaymentStatementLinesProps) {
  const [filters, setFilters] = useState<FloorChapterFilters>(NO_FLOOR_CHAPTER_FILTERS);
  const levels = useMemo(() => listLevels(statement.lines), [statement.lines]);
  const chapters = useMemo(() => listChapters(statement.lines), [statement.lines]);
  const visibleLines = filterByFloorAndChapter(statement.lines, filters);
  const groups = groupLinesByChapter(visibleLines);
  const money = (amount: number) => formatAmount(amount, statement.currency);

  return (
    <Card className="flex flex-col gap-3 p-4 print:break-before-page print:border-0 print:p-0 print:shadow-none md:p-5">
      <div className="flex flex-col gap-0.5">
        <h2 className="text-lg font-semibold text-content-strong print:text-sm md:text-base">Detalle por partida</h2>
        <p className="text-sm text-content-muted print:text-[11px]">
          Contratado = costo directo total × peso de la partida. Se paga lo verificado con evidencias aprobadas;
          lo declarado que falta verificar queda por verificar.
          {canEditDeclared && " Puedes corregir el avance declarado mientras el estado de pago no se envíe."}
        </p>
      </div>

      <div className="flex flex-wrap items-end gap-3 print:hidden">
        <div className="flex flex-col gap-1">
          <label htmlFor="payment-filter-level" className="text-sm text-content-muted">Piso</label>
          <select
            id="payment-filter-level"
            value={filters.level}
            onChange={(event) => setFilters((current) => ({ ...current, level: event.target.value }))}
            className={cn(SELECT, "min-w-40")}
          >
            <option value={ALL_FILTER}>Todos</option>
            <option value={GLOBAL_LEVEL_FILTER}>Todo el proyecto</option>
            {levels.map((level) => <option key={level} value={String(level)}>{formatLevel(level)}</option>)}
          </select>
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="payment-filter-chapter" className="text-sm text-content-muted">Capítulo</label>
          <select
            id="payment-filter-chapter"
            value={filters.chapter}
            onChange={(event) => setFilters((current) => ({ ...current, chapter: event.target.value }))}
            className={cn(SELECT, "min-w-56 max-w-full")}
          >
            <option value={ALL_FILTER}>Todos</option>
            {chapters.map((chapter) => <option key={chapter} value={chapter}>{chapter}</option>)}
          </select>
        </div>
        <p className="ml-auto text-sm text-content-muted" aria-live="polite">
          {`${visibleLines.length} de ${statement.lines.length} partidas`}
        </p>
      </div>

      <div className="overflow-x-auto print:overflow-visible">
        <table className="w-full min-w-[1040px] text-left text-sm print:min-w-0 print:text-[9px]">
          <thead className="text-content-muted">
            <tr>
              {HEADERS.map((header, index) => (
                <th key={header} className={index < 2 ? "px-2 py-1.5 font-medium print:px-1" : `${CELL} font-medium`}>{header}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {groups.length === 0 && (
              <tr>
                <td colSpan={HEADERS.length} className="px-2 py-4 text-center text-content-muted">
                  No hay partidas con estos filtros.
                </td>
              </tr>
            )}
            {groups.map((group) => (
              <Fragment key={group.chapter}>
                <tr className="border-t border-line/15 bg-hover/[0.03] font-semibold text-content-strong print:break-inside-avoid">
                  <td className="px-2 py-1.5 print:px-1" colSpan={2}>{group.chapter}</td>
                  <td className={CELL}>{money(group.contractedAmount)}</td>
                  <td className={CELL} />
                  <td className={CELL} />
                  <td className={CELL}>{money(group.pendingAmount)}</td>
                  <td className={CELL}>{money(group.accumulatedAmount)}</td>
                  <td className={CELL}>{money(group.previousAmount)}</td>
                  <td className={CELL}>{money(group.periodAmount)}</td>
                  <td />
                </tr>
                {group.lines.map((line) => (
                  <tr key={line.workItemId} className="border-t border-line/[0.06] print:break-inside-avoid">
                    <td className="tabular px-2 py-1.5 text-content-muted print:px-1 print:py-0.5">{line.edtCode ?? "—"}</td>
                    <td className="px-2 py-1.5 text-content-strong print:px-1 print:py-0.5">
                      {line.name}
                      {line.level !== null && (
                        <span className="ml-1.5 text-xs text-content-muted print:text-[8px]">{formatLevel(line.level)}</span>
                      )}
                    </td>
                    <td className={CELL}>{money(line.contractedAmount)}</td>
                    <td className={CELL}>
                      {canEditDeclared
                        ? <DeclaredProgressInput key={`${line.workItemId}-${line.declaredPct}`} statementNumber={statement.number} line={line} />
                        : line.declaredPct === null ? "—" : `${formatDecimal(line.declaredPct)} %`}
                    </td>
                    <td className={`${CELL} font-semibold`}>{`${formatDecimal(line.verifiedPct)} %`}</td>
                    <td className={`${CELL} ${line.pendingAmount > 0 ? "text-amber-800" : ""}`}>{money(line.pendingAmount)}</td>
                    <td className={CELL}>{money(line.accumulatedAmount)}</td>
                    <td className={CELL}>{money(line.previousAmount)}</td>
                    <td className={`${CELL} font-semibold text-content-strong`}>{money(line.periodAmount)}</td>
                    <td className="px-2 py-1.5 text-right print:px-1 print:py-0.5">
                      {line.evidenceIds.length === 0
                        ? <span className="text-content-muted">—</span>
                        : (
                            <Link
                              href={`/plan?workItem=${encodeURIComponent(line.workItemId)}`}
                              className="font-medium text-brand-700 underline-offset-2 hover:underline print:text-content-strong print:no-underline"
                              title="Ver la partida y sus evidencias aprobadas"
                            >
                              {line.evidenceIds.join(", ")}
                            </Link>
                          )}
                    </td>
                  </tr>
                ))}
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}
