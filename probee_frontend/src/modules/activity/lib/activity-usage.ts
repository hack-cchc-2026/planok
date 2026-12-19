export interface LlmUsage {
  provider: string;
  model: string;
  calls: number;
  inputTokens: number;
  outputTokens: number;
  totalTokens: number;
  pricing: { currency: string; inputPerMillion: number; outputPerMillion: number; asOf: string } | null;
  cost: { input: number; output: number; total: number } | null;
}

const TOKENS = new Intl.NumberFormat("es-CL");
const MONEY = new Intl.NumberFormat("es-CL", { style: "currency", currency: "USD", minimumFractionDigits: 4, maximumFractionDigits: 6 });
const PRICE = new Intl.NumberFormat("es-CL", { style: "currency", currency: "USD", minimumFractionDigits: 2, maximumFractionDigits: 4 });

export function formatTokens(value: number): string {
  return TOKENS.format(value);
}

export function formatUsd(value: number): string {
  return MONEY.format(value);
}

export function formatUsdPrice(value: number): string {
  return PRICE.format(value);
}

/** Consumo de tokens que el servidor guarda en el detalle de la actividad del asistente. */
export function getUsage(details: Record<string, unknown>): LlmUsage | null {
  const usage = details.usage;
  if (typeof usage !== "object" || usage === null)
    return null;
  const candidate = usage as Partial<LlmUsage>;
  return typeof candidate.totalTokens === "number" ? (candidate as LlmUsage) : null;
}

export interface UsageTotals {
  inputTokens: number;
  outputTokens: number;
  totalTokens: number;
  cost: number;
  unpricedTokens: number;
}

export function sumUsage(entries: { details: Record<string, unknown> }[]): UsageTotals | null {
  const totals: UsageTotals = { inputTokens: 0, outputTokens: 0, totalTokens: 0, cost: 0, unpricedTokens: 0 };
  let found = false;
  for (const entry of entries) {
    const usage = getUsage(entry.details);
    if (!usage)
      continue;
    found = true;
    totals.inputTokens += usage.inputTokens;
    totals.outputTokens += usage.outputTokens;
    totals.totalTokens += usage.totalTokens;
    if (usage.cost)
      totals.cost += usage.cost.total;
    else
      totals.unpricedTokens += usage.totalTokens;
  }
  return found ? totals : null;
}
