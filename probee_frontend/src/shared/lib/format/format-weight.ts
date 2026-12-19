const BASIS_POINTS_PER_PERCENT = 100;

const weightFormatter = new Intl.NumberFormat("es-CL", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

/** Muestra un peso en puntos base (10.000 = 100 %) como porcentaje con dos decimales. */
export function formatWeight(weightBp: number): string {
  return `${weightFormatter.format(weightBp / BASIS_POINTS_PER_PERCENT)} %`;
}
