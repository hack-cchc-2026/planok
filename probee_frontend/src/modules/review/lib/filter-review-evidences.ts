import type { Evidence, WorkItem } from "@/types";
import type { ReviewFilters } from "./review-constants";

function normalize(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036F]/g, "").toLowerCase();
}

export function filterReviewEvidences(
  evidences: Evidence[],
  workItemsById: Map<string, WorkItem>,
  filters: ReviewFilters,
): Evidence[] {
  const normalizedQuery = normalize(filters.query.trim());

  return evidences.filter((evidence) => {
    const workItem = workItemsById.get(evidence.workItemId);
    const searchableText = `${evidence.workItemId} ${workItem?.name ?? ""} ${evidence.auditor}`;
    const matchesQuery = !normalizedQuery || normalize(searchableText).includes(normalizedQuery);
    const matchesZone = !filters.zoneId || workItem?.zoneId === filters.zoneId;

    return matchesQuery && matchesZone && evidence.status === filters.status;
  });
}
