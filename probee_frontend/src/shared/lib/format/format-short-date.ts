const MONTHS = [
  "ene",
  "feb",
  "mar",
  "abr",
  "may",
  "jun",
  "jul",
  "ago",
  "sep",
  "oct",
  "nov",
  "dic",
] as const;

export function formatShortDate(isoDate: string): string {
  const [, monthPart, dayPart] = isoDate.split("-");
  const monthIndex = Number(monthPart) - 1;

  return `${Number(dayPart)} ${MONTHS[monthIndex] ?? ""}`;
}
