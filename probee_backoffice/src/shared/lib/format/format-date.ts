const DATE_FORMAT = new Intl.DateTimeFormat("es-CL", { day: "numeric", month: "short", year: "numeric" });

export function formatDate(isoDate: string): string {
  return DATE_FORMAT.format(new Date(isoDate));
}
