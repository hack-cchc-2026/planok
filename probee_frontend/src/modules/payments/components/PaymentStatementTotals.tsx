import { formatDecimal } from "@/shared/lib/format";
import { Card } from "@/shared/ui";
import type { PaymentStatement } from "@/types";

import { currencyLabel, formatAmount, formatClp } from "../lib";

interface PaymentStatementTotalsProps {
  statement: PaymentStatement;
}

export function PaymentStatementTotals({ statement }: PaymentStatementTotalsProps) {
  const { totals, currency } = statement;
  const money = (amount: number) => formatAmount(amount, currency);
  const rows: [string, number, boolean?][] = [
    ["Costo directo verificado en este período", totals.periodDirectCost],
    [`Gastos generales (${formatDecimal(statement.overheadPct)} %)`, totals.overhead],
    [`Utilidades (${formatDecimal(statement.profitPct)} %)`, totals.profit],
    ["Neto del período", totals.net, true],
    [`Retención (${formatDecimal(statement.retentionPct)} %)`, -totals.retention === 0 ? 0 : -totals.retention],
    [`IVA (${formatDecimal(statement.vatPct)} %)`, totals.vat],
  ];

  return (
    <section aria-label="Totales" className="grid gap-4 print:grid-cols-2 print:gap-2 md:grid-cols-2">
      <Card className="flex flex-col gap-3 p-4 print:break-inside-avoid print:p-3 print:shadow-none md:p-5">
        <h2 className="text-lg font-semibold text-content-strong print:text-sm md:text-base">A pagar en este estado</h2>
        <table className="w-full text-sm print:text-[11px]">
          <tbody>
            {rows.map(([label, amount, isStrong]) => (
              <tr key={label} className={isStrong ? "border-t border-line/15 font-semibold" : undefined}>
                <td className="py-1 pr-3 text-content">{label}</td>
                <td className="tabular py-1 text-right text-content-strong">{money(amount)}</td>
              </tr>
            ))}
            <tr className="border-t-2 border-line/25 text-base font-semibold print:text-xs">
              <td className="py-1.5 pr-3 text-content-strong">{`Total a pagar (${currencyLabel(currency)})`}</td>
              <td className="tabular py-1.5 text-right text-content-strong">{money(totals.totalToPay)}</td>
            </tr>
            {totals.totalToPayClp !== null && currency !== "CLP" && (
              <tr>
                <td className="py-1 pr-3 text-content-muted">Equivalente en pesos</td>
                <td className="tabular py-1 text-right text-content-muted">{formatClp(totals.totalToPayClp)}</td>
              </tr>
            )}
          </tbody>
        </table>
      </Card>

      <Card className="flex flex-col gap-3 p-4 print:break-inside-avoid print:p-3 print:shadow-none md:p-5">
        <h2 className="text-lg font-semibold text-content-strong print:text-sm md:text-base">Declarado contra verificado</h2>
        <p className="text-sm text-content-muted print:text-[11px]">
          Se paga solo lo verificado en terreno. Lo declarado que falta verificar queda por verificar.
        </p>
        <dl className="grid grid-cols-2 gap-3 text-sm print:text-[11px]">
          <Figure label="Contratado (costo directo)" value={money(totals.contractedDirectCost)} />
          <Figure
            label="Declarado por la constructora"
            value={`${money(totals.declaredDirectCost)} · ${formatDecimal(totals.declaredPct)} %`}
          />
          <Figure
            label="Verificado acumulado"
            value={`${money(totals.verifiedDirectCost)} · ${formatDecimal(totals.verifiedPct)} %`}
            tone="text-emerald-800"
          />
          <Figure label="Por verificar" value={money(totals.pendingDirectCost)} tone="text-amber-800" />
          <Figure label="Pagado en estados anteriores" value={money(totals.previousDirectCost)} />
          <Figure label="Este período" value={money(totals.periodDirectCost)} />
        </dl>
      </Card>
    </section>
  );
}

function Figure({ label, value, tone }: { label: string; value: string; tone?: string }) {
  return (
    <div className="flex flex-col gap-0.5">
      <dt className="text-content-muted">{label}</dt>
      <dd className={`tabular font-semibold ${tone ?? "text-content-strong"}`}>{value}</dd>
    </div>
  );
}
