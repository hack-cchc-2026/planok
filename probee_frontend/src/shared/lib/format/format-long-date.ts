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

export function formatLongDate(isoDate: string): string {
  const [yearPart, monthPart, dayPart] = isoDate.split("-");
  const monthIndex = Number(monthPart) - 1;

  return `${Number(dayPart)} ${MONTHS[monthIndex] ?? ""} ${yearPart}`;
}
