import { formatWeight } from "@/shared/lib/format";
import type { ImportProposal, ImportWorkItem } from "@/types";

export const TOTAL_BASIS_POINTS = 10_000;

export function percentToBasisPoints(percent: number): number {
  return Math.round(percent * 100);
}

export function sumPaymentWeights(items: ImportWorkItem[]): number {
  return items.reduce((sum, item) => sum + (item.kind === "pago" ? item.weightBp : 0), 0);
}

/** Lo que impide aplicar la propuesta; el servidor revisa lo mismo. */
export function findWorkItemProblems(items: ImportWorkItem[]): string[] {
  const problems: string[] = [];
  const weightSum = sumPaymentWeights(items);

  if (items.length === 0)
    problems.push("No hay partidas para guardar.");

  if (items.length > 0 && weightSum !== TOTAL_BASIS_POINTS)
    problems.push(`Los pesos de las partidas de pago suman ${formatWeight(weightSum)}; deben sumar 100 %.`);

  for (const item of items) {
    if (item.name.trim() === "")
      problems.push(`La partida ${item.edtCode ?? item.id} no tiene nombre.`);

    if (item.kind === "control" && item.weightBp !== 0)
      problems.push(`«${item.name}» es de control y no puede tener peso.`);

    if (item.plannedStart && item.plannedStart > item.plannedDate)
      problems.push(`«${item.name}» empieza después de su término.`);
  }

  return problems;
}

/** Al pasar una partida a control su peso queda en 0, como en el servidor. */
export function updateWorkItem(items: ImportWorkItem[], id: string, changes: Partial<ImportWorkItem>): ImportWorkItem[] {
  return items.map((item) => {
    if (item.id !== id)
      return item;

    const updated = { ...item, ...changes };

    return updated.kind === "control" ? { ...updated, weightBp: 0 } : updated;
  });
}

/** La propuesta trae datos que el asistente transcribió desde un presupuesto o una Gantt en PDF. */
export function readsPdfWithModel(proposal: ImportProposal): boolean {
  return !!proposal.budget?.readByModel || proposal.workItems.some((item) => item.readByModel);
}
