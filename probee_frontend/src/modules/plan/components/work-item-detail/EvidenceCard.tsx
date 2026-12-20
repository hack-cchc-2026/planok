import { MessageSquareText, UserRound } from "lucide-react";
import {
  EVIDENCE_STATUS_LABELS,
  EVIDENCE_STATUS_TONES,
  RESULT_LABELS,
} from "@/shared/lib/constants";
import { formatDateTime, formatDecimal, formatPerson } from "@/shared/lib/format";
import { Badge } from "@/shared/ui";
import {
  EvidenceFlagList,
  EvidencePhotoList,
  EvidenceReviewNote,
} from "@/shared/ui/evidence";
import type { Evidence, Geofence } from "@/types";

interface EvidenceCardProps {
  evidence: Evidence;
  geofence: Geofence;
  workItemName: string;
}

export function EvidenceCard({ evidence, geofence, workItemName }: EvidenceCardProps) {
  return (
    <article className="flex flex-col gap-4 rounded-2xl border border-line/10 bg-canvas/60 p-4">
      <header className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-sm">
          <UserRound className="h-4 w-4 text-content-muted" aria-hidden />
          <span className="font-semibold text-content-strong">{formatPerson(evidence.auditor, evidence.auditorCompany)}</span>
          <span className="text-content-muted">{`· ${formatDateTime(evidence.registeredAt)}`}</span>
        </div>
        <div className="flex items-center gap-2">
          <Badge tone="neutral">{RESULT_LABELS[evidence.result]}</Badge>
          <Badge tone={EVIDENCE_STATUS_TONES[evidence.status]}>
            {EVIDENCE_STATUS_LABELS[evidence.status]}
          </Badge>
        </div>
      </header>

      <EvidencePhotoList
        photos={evidence.photos}
        geofence={geofence}
        workItemName={workItemName}
      />

      <EvidenceFlagList flags={evidence.flags} />

      {evidence.progressPct != null && (
        <p className="text-sm text-content">
          <span className="text-content-muted">Avance que se ve ejecutado: </span>
          <span className="tabular font-semibold text-content-strong">{`${formatDecimal(evidence.progressPct)} %`}</span>
        </p>
      )}

      {evidence.comment && (
        <p className="flex items-start gap-2 text-sm text-content">
          <MessageSquareText className="mt-0.5 h-4 w-4 shrink-0 text-content-muted" aria-hidden />
          {evidence.comment}
        </p>
      )}

      <EvidenceReviewNote evidence={evidence} />
    </article>
  );
}
