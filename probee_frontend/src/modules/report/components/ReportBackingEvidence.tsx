import { FileX } from "lucide-react";

import { EmptyState } from "@/shared/ui";
import type { BackingEvidence } from "@/types";

import { splitBackingEvidences } from "../lib";
import { BackingListRow } from "./BackingListRow";
import { BackingThumbnail } from "./BackingThumbnail";
import { ReportSection } from "./ReportSection";

interface ReportBackingEvidenceProps {
  backingEvidences: BackingEvidence[];
}

export function ReportBackingEvidence({ backingEvidences }: ReportBackingEvidenceProps) {
  const { withThumbnail, listed } = splitBackingEvidences(backingEvidences);

  return (
    <ReportSection
      className="md:col-span-2 xl:col-span-1"
      title="Evidencia de respaldo"
      description="Partidas cumplidas, de la verificación más reciente a la más antigua."
    >
      {backingEvidences.length === 0
        ? (
            <EmptyState icon={FileX} title="Sin partidas cumplidas" message="Aún no hay evidencia verificada." />
          )
        : (
            <>
              <ul className="grid grid-cols-2 gap-3 print:grid-cols-4 print:gap-2 md:grid-cols-4 xl:grid-cols-2">
                {withThumbnail.map((backingEvidence) => (
                  <BackingThumbnail key={backingEvidence.evidenceId} backingEvidence={backingEvidence} />
                ))}
              </ul>
              {listed.length > 0 && (
                <ul className="flex flex-col divide-y divide-line/[0.07] border-t border-line/[0.07]">
                  {listed.map((backingEvidence) => (
                    <BackingListRow key={backingEvidence.evidenceId} backingEvidence={backingEvidence} />
                  ))}
                </ul>
              )}
            </>
          )}
    </ReportSection>
  );
}
