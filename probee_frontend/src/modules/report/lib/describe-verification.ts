import { formatDateTime, formatPerson } from "@/shared/lib/format";
import type { BackingEvidence } from "@/types";

export function describeVerification(backingEvidence: BackingEvidence): string {
  const when = formatDateTime(backingEvidence.verifiedAt);

  if (backingEvidence.reviewedBy === null)
    return `Verificada el ${when}`;

  return `Verificada por ${formatPerson(backingEvidence.reviewedBy, backingEvidence.reviewedByCompany)} el ${when}`;
}
