import { formatDecimal } from "@/shared/lib/format";
import { Card } from "@/shared/ui";
import type { PaymentStatement, PaymentStatementClpTotals } from "@/types";

import { currencyLabel, formatAmount, formatClp } from "../lib";

interface PaymentStatementTotalsProps {
  statement: PaymentStatement;
}

type ClpKey = keyof PaymentStatementClpTotals;

/** El signo menos solo si hay algo que restar (sin "-0,00"). */
function negative(amount: number): number {
  return amount === 0 ? 0 : -amount;
}

export function PaymentStatementTotals({ statement }: PaymentStatementTotalsProps) {
  const { totals, totalsClp, currency } = statement;
  const money = (amount: number) => formatAmount(amount, currency);
  const showsClp = totalsClp !== null && currency !== "CLP";
  const rows: { label: string; amount: number; clpKey: ClpKey; isStrong?: boolean; isNegative?: boolean }[] = [
    { label: "Costo directo verificado en este período", amount: totals.periodDirectCost, clpKey: "periodDirectCost" },
    { label: `Gastos generales (${formatDecimal(statement.overheadPct)} %)`, amount: totals.overhead, clpKey: "overhead" },
    { label: `Utilidades (${formatDecimal(statement.profitPct)} %)`, amount: totals.profit, clpKey: "profit" },
    { label: "Neto del período", amount: totals.net, clpKey: "net", isStrong: true },
    { label: `IVA (${formatDecimal(statement.vatPct)} %)`, amount: totals.vat, clpKey: "vat" },
    {
      label: `Retención (${formatDecimal(statement.retentionPct)} %)`,
      amount: totals.retention,
      clpKey: "retention",
      isNegative: true,
    },
  ];

  return (
    <section aria-label="Totales" className="grid gap-4 print:grid-cols-2 print:gap-2 md:grid-cols-2">
      <Card className="flex flex-col gap-3 p-4 print:break-inside-avoid print:p-3 print:shadow-none md:p-5">
        <h2 className="text-lg font-semibold text-content-strong print:text-sm md:text-base">A pagar en este estado</h2>
        <table className="w-full text-sm print:text-[11px]">
          {showsClp && (
            <thead className="text-content-muted">
              <tr>
                <th className="py-1 pr-3 text-left font-medium" />
                <th className="py-1 text-right font-medium">{currencyLabel(currency)}</th>
                <th className="py-1 pl-3 text-right font-medium">Pesos</th>
              </tr>
            </thead>
          )}
          <tbody>
            {rows.map((row) => (
              <tr key={row.label} className={row.isStrong ? "border-t border-line/15 font-semibold" : undefined}>
                <td className="py-1 pr-3 text-content">{row.label}</td>
                <td className="tabular whitespace-nowrap py-1 text-right text-content-strong">
                  {money(row.isNegative ? negative(row.amount) : row.amount)}
                </td>
                {showsClp && (
                  <td className="tabular whitespace-nowrap py-1 pl-3 text-right text-content-muted">
                    {formatClp(row.isNegative ? negative(totalsClp[row.clpKey]) : totalsClp[row.clpKey])}
                  </td>
                )}
              </tr>
            ))}
            <tr className="border-t-2 border-line/25 text-base font-semibold print:text-xs">
              <td className="py-1.5 pr-3 text-content-strong">{`Total a pagar (${currencyLabel(currency)})`}</td>
              <td className="tabular whitespace-nowrap py-1.5 text-right text-content-strong">{money(totals.totalToPay)}</td>
              {showsClp && (
                <td className="tabular whitespace-nowrap py-1.5 pl-3 text-right text-content-strong">{formatClp(totalsClp.totalToPay)}</td>
              )}
            </tr>
          </tbody>
        </table>
        <p className="text-xs text-content-muted print:text-[9px]">
          Total a pagar = neto + IVA − retención.
          {showsClp && statement.ufValue !== null && ` Pesos con UF de ${formatClp(statement.ufValue)}.`}
        </p>
      </Card>

      <Card className="flex flex-col gap-3 p-4 print:break-inside-avoid print:p-3 print:shadow-none md:p-5">
        <h2 className="text-lg font-semibold text-content-strong print:text-sm md:text-base">Declarado contra verificado</h2>
        <p className="text-sm text-content-muted print:text-[11px]">
          Se paga solo lo verificado con evidencias aprobadas. Lo declarado que falta verificar queda por verificar.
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
