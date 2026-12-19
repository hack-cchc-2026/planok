export function formatDeviationPoints(deviationPoints: number): string {
  const sign = deviationPoints > 0 ? "+" : "";

  return `${sign}${deviationPoints} pts`;
}
