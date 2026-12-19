/** Lee un porcentaje escrito con coma o punto decimal; null si no es un número de 0 a 100. */
export function parseDeclaredPct(value: string): number | null {
  const normalized = value.trim().replace(",", ".");
  if (normalized === "")
    return null;

  const parsed = Number(normalized);
  if (!Number.isFinite(parsed) || parsed < 0 || parsed > 100)
    return null;

  return Math.round(parsed * 100) / 100;
}
