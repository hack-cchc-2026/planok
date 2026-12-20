const ISO_DATE_PATTERN = /^(\d{4})-(\d{2})-(\d{2})$/;
const CALENDAR_CELLS = 42;
const DAYS_PER_WEEK = 7;

export interface CalendarDay {
  iso: string;
  day: number;
  isCurrentMonth: boolean;
}

export interface CalendarMonth {
  year: number;
  monthIndex: number;
}

function toIso(timestamp: number): string {
  return new Date(timestamp).toISOString().slice(0, 10);
}

export function parseIsoDate(iso: string): CalendarMonth & { day: number } | null {
  const match = ISO_DATE_PATTERN.exec(iso);

  if (!match)
    return null;

  return { year: Number(match[1]), monthIndex: Number(match[2]) - 1, day: Number(match[3]) };
}

export function todayIso(now: Date = new Date()): string {
  return toIso(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));
}

export function addDays(iso: string, days: number): string {
  const parsed = parseIsoDate(iso);

  if (!parsed)
    return iso;

  return toIso(Date.UTC(parsed.year, parsed.monthIndex, parsed.day + days));
}

export function shiftMonth(month: CalendarMonth, offset: number): CalendarMonth {
  const shifted = new Date(Date.UTC(month.year, month.monthIndex + offset, 1));

  return { year: shifted.getUTCFullYear(), monthIndex: shifted.getUTCMonth() };
}

export function buildCalendarDays({ year, monthIndex }: CalendarMonth): CalendarDay[] {
  const firstWeekday = new Date(Date.UTC(year, monthIndex, 1)).getUTCDay();
  const leadingDays = (firstWeekday + DAYS_PER_WEEK - 1) % DAYS_PER_WEEK;
  const days: CalendarDay[] = [];

  for (let cell = 0; cell < CALENDAR_CELLS; cell++) {
    const date = new Date(Date.UTC(year, monthIndex, 1 - leadingDays + cell));

    days.push({
      iso: date.toISOString().slice(0, 10),
      day: date.getUTCDate(),
      isCurrentMonth: date.getUTCMonth() === monthIndex,
    });
  }

  return days;
}

const monthFormatter = new Intl.DateTimeFormat("es-CL", { month: "long", year: "numeric", timeZone: "UTC" });
const displayFormatter = new Intl.DateTimeFormat("es-CL", { day: "2-digit", month: "short", year: "numeric", timeZone: "UTC" });
const longFormatter = new Intl.DateTimeFormat("es-CL", { weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

export function formatMonthLabel({ year, monthIndex }: CalendarMonth): string {
  const label = monthFormatter.format(new Date(Date.UTC(year, monthIndex, 1))).replace(" de ", " ");

  return label.charAt(0).toUpperCase() + label.slice(1);
}

export function formatDisplayDate(iso: string): string {
  const parsed = parseIsoDate(iso);

  if (!parsed)
    return "";

  return displayFormatter.format(new Date(Date.UTC(parsed.year, parsed.monthIndex, parsed.day))).replace(/\./g, "").replace("sept", "sep");
}

export function formatLongDate(iso: string): string {
  const parsed = parseIsoDate(iso);

  return parsed ? longFormatter.format(new Date(Date.UTC(parsed.year, parsed.monthIndex, parsed.day))) : "";
}
