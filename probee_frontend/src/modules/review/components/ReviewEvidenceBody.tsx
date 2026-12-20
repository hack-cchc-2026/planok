import { MessageSquareText, UserRound } from "lucide-react";
import { formatDateTime, formatDecimal, formatPerson } from "@/shared/lib/format";
import {
  CriteriaList,
  EvidenceFlagList,
  EvidenceMediaList,
  EvidencePhotoList,
  EvidenceReviewNote,
} from "@/shared/ui/evidence";
import type { Evidence, Geofence, WorkItem } from "@/types";

interface ReviewEvidenceBodyProps {
  evidence: Evidence;
  workItem: WorkItem;
  geofence: Geofence;
}

export function ReviewEvidenceBody({ evidence, workItem, geofence }: ReviewEvidenceBodyProps) {
  const hasReviewData = evidence.reviewedBy !== null || evidence.rejectionReason !== null || Boolean(evidence.declaredResult);

  return (
    <div className="flex flex-col gap-6">
      <p className="flex flex-wrap items-center gap-x-2 text-base md:text-sm">
        <UserRound className="h-4 w-4 text-content-muted" aria-hidden />
        <span className="font-semibold text-content-strong">{formatPerson(evidence.auditor, evidence.auditorCompany)}</span>
        <span className="text-content-muted">{`· ${formatDateTime(evidence.registeredAt)}`}</span>
      </p>

      {hasReviewData && (
        <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3">
          <EvidenceReviewNote evidence={evidence} />
        </div>
      )}

      <section aria-labelledby="review-photos-title" className="flex flex-col gap-3">
        <h3 id="review-photos-title" className="text-base font-semibold text-content-strong md:text-sm">
          {`Fotos (${evidence.photos.length})`}
        </h3>
        <EvidencePhotoList
          photos={evidence.photos}
          geofence={geofence}
          workItemName={workItem.name}
          isZoomable
        />
      </section>

      {(evidence.media?.length ?? 0) > 0 && (
        <section aria-labelledby="review-media-title" className="flex flex-col gap-3">
          <h3 id="review-media-title" className="text-base font-semibold text-content-strong md:text-sm">
            {`Videos y audios (${evidence.media?.length ?? 0})`}
          </h3>
          <EvidenceMediaList media={evidence.media ?? []} geofence={geofence} />
        </section>
      )}
      {evidence.flags.length > 0 && (
        <section aria-labelledby="review-flags-title" className="flex flex-col gap-3">
          <h3 id="review-flags-title" className="text-base font-semibold text-content-strong md:text-sm">
            Advertencias
          </h3>
          <EvidenceFlagList flags={evidence.flags} />
        </section>
      )}

      <section aria-labelledby="review-criteria-title" className="flex flex-col gap-3">
        <h3 id="review-criteria-title" className="text-base font-semibold text-content-strong md:text-sm">
          Criterios cumplidos
        </h3>
        <CriteriaList criteria={workItem.criteria} criteriaMet={evidence.criteriaMet} sources={workItem.criteriaSources} />
      </section>

      {evidence.progressPct != null && (
        <p className="text-base text-content md:text-sm">
          <span className="text-content-muted">Avance que declara el auditor: </span>
          <span className="tabular font-semibold text-content-strong">{`${formatDecimal(evidence.progressPct)} %`}</span>
        </p>
      )}

      {evidence.comment && (
        <section aria-labelledby="review-comment-title" className="flex flex-col gap-2">
          <h3 id="review-comment-title" className="text-base font-semibold text-content-strong md:text-sm">
            Comentario
          </h3>
          <p className="flex items-start gap-2 text-base text-content md:text-sm">
            <MessageSquareText className="mt-0.5 h-4 w-4 shrink-0 text-content-muted" aria-hidden />
            {evidence.comment}
          </p>
        </section>
      )}
    </div>
  );
}
