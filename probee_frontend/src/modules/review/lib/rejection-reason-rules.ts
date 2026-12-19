import { REJECTION_REASON_MAX_LENGTH } from "./review-constants";

export function isRejectionReasonValid(reason: string): boolean {
  const trimmedLength = reason.trim().length;

  return trimmedLength > 0 && trimmedLength <= REJECTION_REASON_MAX_LENGTH;
}

export function normalizeRejectionReason(reason: string): string {
  return reason.trim();
}
