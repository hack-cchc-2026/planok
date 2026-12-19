import type { Evidence } from "@/types";

export function findLatestEvidences(evidences: Evidence[]): Record<string, Evidence> {
  const latestByWorkItem: Record<string, Evidence> = {};

  for (const evidence of evidences) {
    const current = latestByWorkItem[evidence.workItemId];

    if (!current || evidence.registeredAt > current.registeredAt)
      latestByWorkItem[evidence.workItemId] = evidence;
  }

  return latestByWorkItem;
}
