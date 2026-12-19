"use client";

import { formatTokens, formatUsd, formatUsdPrice, type LlmUsage, type UsageTotals } from "../lib/activity-usage";

export function UsageDetail({ usage }: { usage: LlmUsage }) {
  const rows = [
    { label: "Entrada", tokens: usage.inputTokens, price: usage.pricing?.inputPerMillion, cost: usage.cost?.input },
    { label: "Salida", tokens: usage.outputTokens, price: usage.pricing?.outputPerMillion, cost: usage.cost?.output },
  ];
  return (
    <details className="mt-2 w-full rounded-xl bg-canvas px-3 py-2 text-sm">
      <summary className="cursor-pointer font-medium text-content-strong">Ver detalle del costo estimado</summary>
      <div className="mt-2 overflow-x-auto">
        <table className="w-full min-w-[420px] text-left">
          <thead className="text-content-muted">
            <tr>
              <th className="py-1 pr-3 font-medium">Concepto</th>
              <th className="py-1 pr-3 text-right font-medium">Cantidad (Q)</th>
              <th className="py-1 pr-3 text-right font-medium">Precio por millón (P)</th>
              <th className="py-1 text-right font-medium">Costo (P × Q)</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.label} className="border-t border-line/[0.06]">
                <td className="py-1 pr-3">{row.label}</td>
                <td className="py-1 pr-3 text-right tabular-nums">{`${formatTokens(row.tokens)} tokens`}</td>
                <td className="py-1 pr-3 text-right tabular-nums">{row.price === undefined ? "—" : formatUsdPrice(row.price)}</td>
                <td className="py-1 text-right tabular-nums">{row.cost === undefined ? "—" : formatUsd(row.cost)}</td>
              </tr>
            ))}
            <tr className="border-t border-line/10 font-semibold text-content-strong">
              <td className="py-1 pr-3">Total</td>
              <td className="py-1 pr-3 text-right tabular-nums">{`${formatTokens(usage.totalTokens)} tokens`}</td>
              <td className="py-1 pr-3" />
              <td className="py-1 text-right tabular-nums">{usage.cost ? formatUsd(usage.cost.total) : "—"}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="mt-2 text-xs text-content-muted">
        {usage.pricing
          ? `Estimado con la tarifa de lista de ${usage.pricing.asOf} (USD por millón de tokens). No incluye descuentos por caché ni impuestos.`
          : "Este modelo no tiene tarifa conocida: solo se muestra la cantidad de tokens."}
        {` Modelo: ${usage.model || "—"} · ${usage.calls} ${usage.calls === 1 ? "llamada" : "llamadas"}.`}
      </p>
    </details>
  );
}

export function UsageSummary({ totals }: { totals: UsageTotals }) {
  return (
    <div className="flex flex-wrap items-baseline gap-x-6 gap-y-1 rounded-xl bg-canvas px-4 py-3 text-sm">
      <p className="font-semibold text-content-strong">Consumo del asistente en las acciones listadas</p>
      <p className="tabular-nums">{`Entrada ${formatTokens(totals.inputTokens)} · Salida ${formatTokens(totals.outputTokens)} · Total ${formatTokens(totals.totalTokens)} tokens`}</p>
      <p className="font-semibold tabular-nums text-content-strong">{`Costo estimado ${formatUsd(totals.cost)}`}</p>
      {totals.unpricedTokens > 0 && <p className="text-content-muted">{`${formatTokens(totals.unpricedTokens)} tokens sin tarifa conocida no se suman al costo.`}</p>}
    </div>
  );
}
