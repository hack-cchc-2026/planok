const UF_FORMATTER = new Intl.NumberFormat("es-CL", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const CLP_FORMATTER = new Intl.NumberFormat("es-CL", { maximumFractionDigits: 0 });

/** Monto en la moneda del contrato: UF con dos decimales y pesos sin decimales. */
export function formatAmount(amount: number, currency: string | null): string {
  if (currency === "CLP")
    return formatClp(amount);

  return UF_FORMATTER.format(amount);
}

/** Pesos enteros con separador de miles; el signo va antes del $ ("-$ 1.000"). */
export function formatClp(amount: number): string {
  const formatted = `$ ${CLP_FORMATTER.format(Math.abs(amount))}`;
  return amount < 0 ? `-${formatted}` : formatted;
}

export function currencyLabel(currency: string | null): string {
  return currency === "CLP" ? "pesos" : "UF";
}
