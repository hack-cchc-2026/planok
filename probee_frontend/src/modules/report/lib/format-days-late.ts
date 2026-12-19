export function formatDaysLate(daysLate: number): string {
  return `${daysLate} ${daysLate === 1 ? "día" : "días"}`;
}
