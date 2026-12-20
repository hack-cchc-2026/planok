import { EVIDENCE_STATUS_LABELS, RESULT_LABELS } from "@/shared/lib/constants";
import { formatDateTime, formatPerson } from "@/shared/lib/format";
import type { Evidence } from "@/types";

interface EvidenceReviewNoteProps {
  evidence: Evidence;
}

export function EvidenceReviewNote({ evidence }: EvidenceReviewNoteProps) {
  const reviewLine = evidence.reviewedBy && evidence.reviewedAt
    ? `${EVIDENCE_STATUS_LABELS[evidence.status]} por ${formatPerson(evidence.reviewedBy, evidence.reviewedByCompany)} · ${formatDateTime(evidence.reviewedAt)}`
    : null;

  return (
    <>
      {reviewLine && <p className="text-base md:text-sm text-content-muted">{reviewLine}</p>}
      {evidence.declaredResult && evidence.declaredResult !== evidence.result && (
        <p className="text-base md:text-sm text-content-muted">
          {`El auditor declaró «${RESULT_LABELS[evidence.declaredResult]}»; la revisión lo dejó en «${RESULT_LABELS[evidence.result]}».`}
        </p>
      )}
      {evidence.rejectionReason && (
        <p className="text-base md:text-sm text-red-800">{`Motivo del rechazo: ${evidence.rejectionReason}`}</p>
      )}
    </>
  );
}
