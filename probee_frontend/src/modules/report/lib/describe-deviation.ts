export function describeDeviation(deviationPoints: number): string {
  if (deviationPoints === 0)
    return "La obra va según el plan.";

  const direction = deviationPoints < 0 ? "bajo" : "sobre";

  return `La obra va ${Math.abs(deviationPoints)} puntos ${direction} el plan.`;
}
