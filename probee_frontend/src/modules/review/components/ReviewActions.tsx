import { Loader2 } from "lucide-react";
import { Button } from "@/shared/ui";
import type { ReviewDecision } from "../hooks";

interface ReviewActionsProps {
  decision: ReviewDecision;
}

export function ReviewActions({ decision }: ReviewActionsProps) {
  const { evidence, isSaving, requestConfirm, requestReject, reopen } = decision;
  const isReviewed = evidence.status !== "pendiente";

  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-end">
      {isReviewed && (
        <Button variant="secondary" disabled={isSaving} onClick={reopen}>
          {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
          Reabrir
        </Button>
      )}

      {evidence.status !== "rechazada" && (
        <Button variant="secondary" disabled={isSaving} onClick={requestReject}>
          Rechazar
        </Button>
      )}

      {evidence.status !== "verificada" && (
        <Button disabled={isSaving} onClick={requestConfirm}>
          {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
          Confirmar
        </Button>
      )}
    </div>
  );
}
