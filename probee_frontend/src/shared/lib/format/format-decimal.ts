const decimalFormatter = new Intl.NumberFormat("es-CL", {
  maximumFractionDigits: 1,
});

export function formatDecimal(value: number): string {
  return decimalFormatter.format(value);
}
