import { FLAG_LABELS } from "@/shared/lib/constants";
import type { Evidence, WorkItem } from "@/types";

export interface Alert {
  id: string;
  title: string;
  detail: string;
}

export function buildAlerts(evidences: Evidence[], workItems: WorkItem[]): Alert[] {
  const workItemNames = new Map(workItems.map((workItem) => [workItem.id, workItem.name]));
  const pendingEvidences = evidences
    .filter((evidence) => evidence.status === "pendiente")
    .sort((first, second) => second.registeredAt.localeCompare(first.registeredAt));

  const alerts: Alert[] = [];

  for (const evidence of pendingEvidences) {
    const workItemName = workItemNames.get(evidence.workItemId) ?? evidence.workItemId;

    if (evidence.flags.length > 0) {
      const flagLabels = evidence.flags.map((flag) => FLAG_LABELS[flag]).join(", ");

      alerts.push({
        id: evidence.id,
        title: `${flagLabels} · ${workItemName}`,
        detail: `Registrada por ${evidence.auditor}. Espera revisión.`,
      });
    } else if (evidence.result === "observado") {
      alerts.push({
        id: evidence.id,
        title: `Observada por calidad · ${workItemName}`,
        detail: `Registrada por ${evidence.auditor}. Espera revisión.`,
      });
    }
  }

  return alerts;
}
