import { FileSpreadsheet } from "lucide-react";

import type { ImportBudget } from "@/types";

import { ModelOriginBadge } from "./ModelOriginBadge";
import { StepCard } from "./StepCard";

const amountFormatter = new Intl.NumberFormat("es-CL", { maximumFractionDigits: 2 });

function formatAmount(amount: number | null): string {
  return amount === null ? "—" : amountFormatter.format(amount);
}

const HEAD_CELL_CLASS = "px-4 py-2.5 text-sm font-medium text-content-muted";
const RESPONSIVE_CELL_CLASS
  = "flex items-baseline justify-between gap-3 px-4 py-1 before:text-sm before:text-content-muted before:content-[attr(data-label)] md:table-cell md:py-2.5 md:before:content-none";

interface BudgetTableProps {
  budget: ImportBudget | null;
}

export function BudgetTable({ budget }: BudgetTableProps) {
  if (!budget) {
    return (
      <StepCard title="Presupuesto">
        <p className="flex items-start gap-2 text-base text-content-muted md:text-sm">
          <FileSpreadsheet className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
          No se cargó presupuesto: los pesos se reparten según la duración de cada actividad.
        </p>
      </StepCard>
    );
  }

  return (
    <StepCard
      title="Presupuesto"
      description={(
        <>
          {`${budget.readByModel ? `PDF transcrito por el asistente: ${budget.itemCount} líneas, revisa los montos contra el PDF.` : `Hoja ${budget.sheetName}: ${budget.itemCount} líneas.`} `}
          {budget.directCost === null
            ? "No tienes permiso para ver los montos del presupuesto; las partidas muestran su peso en porcentaje."
            : "Los montos solo se muestran en este paso; las partidas muestran su peso en porcentaje."}
        </>
      )}
    >
      <div className="-mx-4 overflow-hidden border-y border-line/[0.08] md:mx-0 md:rounded-xl md:border">
        <table className="w-full text-left text-base md:text-sm">
          <thead className="hidden bg-canvas/70 md:table-header-group">
            <tr>
              <th scope="col" className={HEAD_CELL_CLASS}>Capítulo</th>
              <th scope="col" className={`${HEAD_CELL_CLASS} text-right`}>Costo directo</th>
              <th scope="col" className={`${HEAD_CELL_CLASS} text-right`}>Partidas de pago</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line/[0.06]">
            {budget.chapters.map((chapter) => (
              <tr key={chapter.code} className="block py-2 transition-colors hover:bg-hover/[0.025] md:table-row md:py-0">
                <td className="block px-4 pb-1 font-medium text-content-strong md:table-cell md:py-2.5 md:font-normal">
                  <span className="tabular mr-1.5 text-content-faint">{chapter.code}</span>
                  {chapter.name}
                  {chapter.readByModel && <ModelOriginBadge page={chapter.page} source={chapter.source} className="ml-2" />}
                </td>
                <td data-label="Costo directo" className={`${RESPONSIVE_CELL_CLASS} tabular text-right text-content-strong`}>
                  {formatAmount(chapter.directCost)}
                </td>
                <td data-label="Partidas de pago" className={`${RESPONSIVE_CELL_CLASS} tabular text-right text-content-strong`}>
                  {chapter.paymentItemCount}
                </td>
              </tr>
            ))}
          </tbody>
          <tfoot className="border-t border-line/15 bg-canvas/50">
            <tr className="flex items-baseline justify-between gap-3 md:table-row">
              <td className="px-4 py-3 font-semibold text-content-strong">Costo directo total</td>
              <td className="tabular px-4 py-3 text-right font-semibold text-content-strong">{formatAmount(budget.directCost)}</td>
              <td className="hidden md:table-cell" />
            </tr>
          </tfoot>
        </table>
      </div>
    </StepCard>
  );
}
