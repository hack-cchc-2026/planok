import { Loader2 } from "lucide-react";
import { Button } from "@/shared/ui";
import type { ReviewDecision } from "../hooks";
import {
  isRejectionReasonValid,
  REJECTION_REASON_MAX_LENGTH,
  REJECTION_REASON_REQUIRED_MESSAGE,
} from "../lib";

interface RejectionFormProps {
  decision: ReviewDecision;
}

export function RejectionForm({ decision }: RejectionFormProps) {
  const { reason, isSaving, setReason, cancel, submitRejection } = decision;
  const isValid = isRejectionReasonValid(reason);

  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-baseline justify-between gap-2">
        <label htmlFor="rejection-reason" className="text-base font-semibold text-content-strong">
          Motivo del rechazo
        </label>
        <span className="tabular text-base md:text-sm text-content-muted">
          {`${reason.length} / ${REJECTION_REASON_MAX_LENGTH}`}
        </span>
      </div>

      <textarea
        id="rejection-reason"
        value={reason}
        maxLength={REJECTION_REASON_MAX_LENGTH}
        rows={3}
        required
        disabled={isSaving}
        aria-describedby={isValid ? undefined : "rejection-reason-hint"}
        onChange={(event) => setReason(event.target.value)}
        className="w-full rounded-xl border border-line/15 bg-surface p-3 text-base text-content-strong focus-visible:outline-2 focus-visible:outline-accent md:text-sm"
      />

      {!isValid && (
        <p id="rejection-reason-hint" className="text-base text-content-muted md:text-sm">
          {REJECTION_REASON_REQUIRED_MESSAGE}
        </p>
      )}

      <div className="flex items-center justify-end gap-3">
        <Button variant="secondary" disabled={isSaving} onClick={cancel}>
          Volver
        </Button>
        <Button className="flex-1 sm:flex-none" disabled={!isValid || isSaving} onClick={submitRejection}>
          {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
          {isSaving ? "Enviando…" : "Rechazar evidencia"}
        </Button>
      </div>
    </div>
  );
}
