import type { PaymentMode, ProjectChanges, ProjectSummary } from "@/types";

export interface ProjectFormValues {
  name: string;
  address: string;
  startDate: string;
  endDate: string;
  cutoffDate: string;
  /** Solo lo elige quien prepara los estados de pago; se fija con el primero. */
  paymentMode?: PaymentMode;
}

function optional(value: string): string | null {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}

/** Solo lo que cambió respecto del proyecto; un campo opcional vacío se envía como null para borrarlo. */
export function buildProjectChanges(project: ProjectSummary, values: ProjectFormValues): ProjectChanges {
  const changes: ProjectChanges = {};
  const name = values.name.trim();

  if (name !== project.name)
    changes.name = name;

  const fields = [
    ["address", optional(values.address), project.address ?? null],
    ["startDate", optional(values.startDate), project.startDate ?? null],
    ["endDate", optional(values.endDate), project.endDate ?? null],
    ["cutoffDate", optional(values.cutoffDate), project.cutoffDate],
  ] as const;

  for (const [key, next, current] of fields) {
    if (next !== current)
      changes[key] = next;
  }

  if (values.paymentMode && values.paymentMode !== (project.paymentMode ?? "hito"))
    changes.paymentMode = values.paymentMode;

  return changes;
}
