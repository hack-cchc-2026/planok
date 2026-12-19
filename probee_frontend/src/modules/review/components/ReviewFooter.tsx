import { ProgressField } from "@/shared/ui/evidence";

import type { ReviewDecision } from "../hooks";
import { FlagConfirmation } from "./FlagConfirmation";
import { RejectionForm } from "./RejectionForm";
import { ReviewActions } from "./ReviewActions";

interface ReviewFooterProps {
  decision: ReviewDecision;
}

export function ReviewFooter({ decision }: ReviewFooterProps) {
  return (
    <div className="flex flex-col gap-3">
      {decision.error && (
        <p role="alert" className="text-base text-red-700 md:text-sm">
          {decision.error}
        </p>
      )}

      {decision.mode === "rejecting" && <RejectionForm decision={decision} />}
      {decision.mode === "confirming_flags" && <FlagConfirmation decision={decision} />}
      {decision.asksProgress && decision.mode !== "rejecting" && decision.evidence.status !== "verificada" && (
        <ProgressField id="review-progress" value={decision.progressPct} onChange={decision.setProgressPct} />
      )}
      {decision.mode === "idle" && <ReviewActions decision={decision} />}
    </div>
  );
}
