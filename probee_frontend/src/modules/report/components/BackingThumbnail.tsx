import { EvidencePhoto } from "@/shared/ui/evidence";
import type { BackingEvidence } from "@/types";

import { describeVerification } from "../lib";

interface BackingThumbnailProps {
  backingEvidence: BackingEvidence;
}

export function BackingThumbnail({ backingEvidence }: BackingThumbnailProps) {
  return (
    <li className="flex flex-col gap-1.5 print:gap-1">
      <EvidencePhoto
        url={backingEvidence.photoUrl}
        alt={`Foto de evidencia de ${backingEvidence.workItemName}`}
      />
      <p className="text-base font-semibold text-content-strong print:text-[11px] md:text-sm">
        {backingEvidence.workItemName}
      </p>
      <p className="text-base text-content-muted print:text-[10px] md:text-sm">
        {describeVerification(backingEvidence)}
      </p>
    </li>
  );
}
