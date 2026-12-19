const UF_FORMATTER = new Intl.NumberFormat("es-CL", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const CLP_FORMATTER = new Intl.NumberFormat("es-CL", { maximumFractionDigits: 0 });

/** Monto en la moneda del contrato: UF con dos decimales y pesos sin decimales. */
export function formatAmount(amount: number, currency: string | null): string {
  if (currency === "CLP")
    return `$ ${CLP_FORMATTER.format(amount)}`;

  return UF_FORMATTER.format(amount);
}

export function formatClp(amount: number): string {
  return `$ ${CLP_FORMATTER.format(amount)}`;
}

export function currencyLabel(currency: string | null): string {
  return currency === "CLP" ? "pesos" : "UF";
}
