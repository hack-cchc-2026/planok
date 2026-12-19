import { FLAG_LABELS } from "@/shared/lib/constants";
import type { ReportFinding } from "@/types";

export function describeFinding(finding: ReportFinding): string {
  if (finding.kind === "observada" || finding.flag === null)
    return `Observada por calidad: ${finding.workItemName}`;

  return `${FLAG_LABELS[finding.flag]} en ${finding.workItemName}`;
}
