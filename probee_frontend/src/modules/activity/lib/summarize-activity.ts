import type { ActivityEntry } from "@/types";

export interface ActivitySummary {
  total: number;
  people: number;
  issues: number;
  byChannel: Record<ActivityEntry["channel"], number>;
}

export function summarizeActivity(entries: ActivityEntry[]): ActivitySummary {
  const byChannel: ActivitySummary["byChannel"] = { web: 0, assistant: 0, mcp: 0 };

  for (const entry of entries)
    byChannel[entry.channel] += 1;

  return {
    total: entries.length,
    people: new Set(entries.map((entry) => entry.userId ?? entry.userEmail)).size,
    issues: entries.filter((entry) => entry.status !== "success").length,
    byChannel,
  };
}
