import type { ActivityEntry } from "@/types";

const TIME_ZONE = "America/Santiago";
const DAY_MS = 24 * 60 * 60 * 1000;

const dayKeyFormatter = new Intl.DateTimeFormat("en-CA", {
  timeZone: TIME_ZONE,
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
});

const dayLabelFormatter = new Intl.DateTimeFormat("es-CL", {
  timeZone: TIME_ZONE,
  weekday: "long",
  day: "numeric",
  month: "long",
});

export interface ActivityDayGroup {
  dayKey: string;
  label: string;
  entries: ActivityEntry[];
}

function toDayKey(date: Date): string {
  return dayKeyFormatter.format(date);
}

function describeDay(dayKey: string, firstEntryDate: Date, now: Date): string {
  if (dayKey === toDayKey(now))
    return "Hoy";

  if (dayKey === toDayKey(new Date(now.getTime() - DAY_MS)))
    return "Ayer";

  const label = dayLabelFormatter.format(firstEntryDate);

  return label.charAt(0).toUpperCase() + label.slice(1);
}

export function groupActivityByDay(entries: ActivityEntry[], now: Date): ActivityDayGroup[] {
  const groups: ActivityDayGroup[] = [];

  for (const entry of entries) {
    const entryDate = new Date(entry.createdAt);
    const dayKey = toDayKey(entryDate);
    const currentGroup = groups[groups.length - 1];

    if (currentGroup && currentGroup.dayKey === dayKey) {
      currentGroup.entries.push(entry);
      continue;
    }

    groups.push({ dayKey, label: describeDay(dayKey, entryDate, now), entries: [entry] });
  }

  return groups;
}
