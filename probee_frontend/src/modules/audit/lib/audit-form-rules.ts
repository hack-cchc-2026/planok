import type { Result } from "@/types";

import { MAX_PHOTOS, MIN_PHOTOS } from "./audit-constants";

interface SubmitState {
  photoCount: number;
  result: Result | null;
  isBusy: boolean;
}

export function canSubmitEvidence({ photoCount, result, isBusy }: SubmitState): boolean {
  return !isBusy && result !== null && photoCount >= MIN_PHOTOS && photoCount <= MAX_PHOTOS;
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
