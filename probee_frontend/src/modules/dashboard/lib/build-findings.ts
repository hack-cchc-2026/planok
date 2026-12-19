import { FLAG_DESCRIPTIONS, FLAG_LABELS } from "@/shared/lib/constants";
import type { Dashboard, Evidence, WorkItem } from "@/types";

export type FindingKind = "flag" | "observed" | "late";

export interface Finding {
  id: string;
  kind: FindingKind;
  title: string;
  detail: string;
}

export function buildFindings(
  evidences: Evidence[],
  workItems: WorkItem[],
  dashboard: Dashboard,
): Finding[] {
  const workItemsById = new Map(workItems.map((workItem) => [workItem.id, workItem]));
  const findings: Finding[] = [];

  for (const evidence of evidences) {
    const workItem = workItemsById.get(evidence.workItemId);
    const workItemName = workItem?.name ?? evidence.workItemId;

    for (const flag of evidence.flags) {
      findings.push({
        id: `${evidence.id}-${flag}`,
        kind: "flag",
        title: `${FLAG_LABELS[flag]} en ${workItemName}`,
        detail: FLAG_DESCRIPTIONS[flag],
      });
    }

    if (evidence.result === "observado" && evidence.status === "pendiente") {
      const criteriaCount = workItem?.criteria.length ?? 0;

      findings.push({
        id: `${evidence.id}-observed`,
        kind: "observed",
        title: `Observada por calidad: ${workItemName}`,
        detail: `Cumple ${evidence.criteriaMet.length} de ${criteriaCount} criterios.`,
      });
    }
  }

  for (const lateWorkItem of dashboard.lateWorkItems) {
    const dayLabel = lateWorkItem.daysLate === 1 ? "día" : "días";

    findings.push({
      id: `${lateWorkItem.workItemId}-late`,
      kind: "late",
      title: `Sin evidencia: ${lateWorkItem.name}`,
      detail: `Debía estar lista hace ${lateWorkItem.daysLate} ${dayLabel}.`,
    });
  }

  return findings;
}
