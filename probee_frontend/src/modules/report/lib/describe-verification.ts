import { formatDateTime } from "@/shared/lib/format";
import type { BackingEvidence } from "@/types";

export function describeVerification(backingEvidence: BackingEvidence): string {
  const when = formatDateTime(backingEvidence.verifiedAt);

  if (backingEvidence.reviewedBy === null)
    return `Verificada el ${when}`;

  return `Verificada por ${backingEvidence.reviewedBy} el ${when}`;
}
