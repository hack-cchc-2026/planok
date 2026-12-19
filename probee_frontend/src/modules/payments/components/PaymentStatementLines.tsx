import Link from "next/link";
import { Fragment } from "react";

import { formatDecimal } from "@/shared/lib/format";
import { Card } from "@/shared/ui";
import type { PaymentStatement } from "@/types";

import { formatAmount, groupLinesByChapter } from "../lib";

interface PaymentStatementLinesProps {
  statement: PaymentStatement;
}

const HEADERS = ["EDT", "Partida", "Contratado", "Declarado", "Verificado", "Acumulado", "Anterior", "Este período", "Por verificar", "Respaldo"];
const CELL = "tabular px-2 py-1.5 text-right print:px-1 print:py-0.5";

export function PaymentStatementLines({ statement }: PaymentStatementLinesProps) {
  const money = (amount: number) => formatAmount(amount, statement.currency);
  const groups = groupLinesByChapter(statement.lines);

  return (
    <Card className="flex flex-col gap-3 p-4 print:break-before-page print:border-0 print:p-0 print:shadow-none md:p-5">
      <div className="flex flex-col gap-0.5">
        <h2 className="text-lg font-semibold text-content-strong print:text-sm md:text-base">Detalle por partida</h2>
        <p className="text-sm text-content-muted print:text-[11px]">
          El monto contratado de cada partida sale del costo directo de su capítulo repartido según su peso.
        </p>
      </div>
      <div className="overflow-x-auto print:overflow-visible">
        <table className="w-full min-w-[980px] text-left text-sm print:min-w-0 print:text-[9px]">
          <thead className="text-content-muted">
            <tr>
              {HEADERS.map((header, index) => (
                <th key={header} className={index < 2 ? "px-2 py-1.5 font-medium print:px-1" : `${CELL} font-medium`}>{header}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {groups.map((group) => (
              <Fragment key={group.chapter}>
                <tr className="border-t border-line/15 bg-hover/[0.03] font-semibold text-content-strong print:break-inside-avoid">
                  <td className="px-2 py-1.5 print:px-1" colSpan={2}>{group.chapter}</td>
                  <td className={CELL}>{money(group.contractedAmount)}</td>
                  <td className={CELL} />
                  <td className={CELL} />
                  <td className={CELL}>{money(group.accumulatedAmount)}</td>
                  <td className={CELL}>{money(group.previousAmount)}</td>
                  <td className={CELL}>{money(group.periodAmount)}</td>
                  <td className={CELL}>{money(group.pendingAmount)}</td>
                  <td />
                </tr>
                {group.lines.map((line) => (
                  <tr key={line.workItemId} className="border-t border-line/[0.06] print:break-inside-avoid">
                    <td className="tabular px-2 py-1.5 text-content-muted print:px-1 print:py-0.5">{line.edtCode ?? "—"}</td>
                    <td className="px-2 py-1.5 text-content-strong print:px-1 print:py-0.5">{line.name}</td>
                    <td className={CELL}>{money(line.contractedAmount)}</td>
                    <td className={CELL}>{line.declaredPct === null ? "—" : `${formatDecimal(line.declaredPct)} %`}</td>
                    <td className={`${CELL} font-semibold`}>{`${formatDecimal(line.verifiedPct)} %`}</td>
                    <td className={CELL}>{money(line.accumulatedAmount)}</td>
                    <td className={CELL}>{money(line.previousAmount)}</td>
                    <td className={`${CELL} font-semibold text-content-strong`}>{money(line.periodAmount)}</td>
                    <td className={`${CELL} ${line.pendingAmount > 0 ? "text-amber-800" : ""}`}>{money(line.pendingAmount)}</td>
                    <td className="px-2 py-1.5 text-right print:px-1 print:py-0.5">
                      {line.evidenceIds.length === 0
                        ? <span className="text-content-muted">—</span>
                        : (
                            <Link
                              href={`/plan?workItem=${encodeURIComponent(line.workItemId)}`}
                              className="font-medium text-brand-700 underline-offset-2 hover:underline print:text-content-strong print:no-underline"
                              title="Ver la partida y sus evidencias en el plano"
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
