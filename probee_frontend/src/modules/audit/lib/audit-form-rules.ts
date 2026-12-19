import type { Result } from "@/types";

import { MAX_PHOTOS, MIN_PHOTOS } from "./audit-constants";

interface SubmitState {
  photoCount: number;
  result: Result | null;
  isBusy: boolean;
  /** Solo en proyectos que pagan por avance parcial: el % que se ve ejecutado (texto del campo). */
  progressPct?: string | null;
}

/** El % de avance de la partida (opcional, de 0 a 100, con coma o punto); null si está vacío o no es válido. */
export function parseProgressPct(value: string): number | null {
  const parsed = Number(value.replace(",", "."));
  return value.trim() !== "" && Number.isFinite(parsed) && parsed >= 0 && parsed <= 100 ? parsed : null;
}

export function canSubmitEvidence({ photoCount, result, isBusy, progressPct = null }: SubmitState): boolean {
  // Opcional: si falta y la evidencia cumple, cuenta como 100 %. Si se escribe, debe ir de 0 a 100.
  const hasValidProgress = progressPct === null || progressPct.trim() === "" || parseProgressPct(progressPct) !== null;

  return !isBusy && result !== null && photoCount >= MIN_PHOTOS && photoCount <= MAX_PHOTOS && hasValidProgress;
}

export function resolveCriteriaForResult(
  result: Result,
  allCriteria: string[],
  currentCriteria: string[],
): string[] {
  if (result === "cumple")
    return allCriteria;

  if (result === "no_ejecutado")
    return [];

  return currentCriteria;
}

export function toggleCriterion(criteriaMet: string[], criterion: string): string[] {
  return criteriaMet.includes(criterion)
    ? criteriaMet.filter((current) => current !== criterion)
    : [...criteriaMet, criterion];
}
