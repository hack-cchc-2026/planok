import type { ActivityEntry } from "@/types";

export type ActivityStatusFilter = ActivityEntry["status"] | "";

function normalize(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036F]/g, "").toLowerCase();
}

export function filterActivity(
  entries: ActivityEntry[],
  query: string,
  status: ActivityStatusFilter,
): ActivityEntry[] {
  const normalizedQuery = normalize(query.trim());

  return entries.filter((entry) => {
    const matchesStatus = !status || entry.status === status;
    const matchesQuery = !normalizedQuery
      || normalize(`${entry.summary} ${entry.userName} ${entry.action}`).includes(normalizedQuery);

    return matchesStatus && matchesQuery;
  });
}
