const MILLISECONDS_PER_DAY = 86_400_000;

export interface DueDateDescription {
  label: string;
  isOverdue: boolean;
}

function toTimestamp(isoDate: string): number {
  return new Date(`${isoDate}T00:00:00Z`).getTime();
}

function pluralizeDays(days: number): string {
  return days === 1 ? "1 día" : `${days} días`;
}

export function describeDueDate(plannedDate: string, today: string): DueDateDescription {
  const daysUntilDue = Math.round(
    (toTimestamp(plannedDate) - toTimestamp(today)) / MILLISECONDS_PER_DAY,
  );

  if (daysUntilDue === 0)
    return { label: "Vence hoy", isOverdue: false };

  if (daysUntilDue > 0)
    return { label: `Vence en ${pluralizeDays(daysUntilDue)}`, isOverdue: false };

  return { label: `Venció hace ${pluralizeDays(Math.abs(daysUntilDue))}`, isOverdue: true };
}
