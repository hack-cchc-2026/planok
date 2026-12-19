import type { CurvePoint } from "@/types";

export function describeCurve(curve: CurvePoint[], today: string): string {
  const lastPoint = curve[curve.length - 1];
  const todayPoint = curve.filter((point) => point.day <= today).pop();

  return `Curva de avance acumulado. Plan final ${lastPoint?.planned ?? 0} % y real a la fecha ${todayPoint?.actual ?? 0} %.`;
}
