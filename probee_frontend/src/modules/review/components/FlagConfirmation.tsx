import { Loader2, ShieldAlert } from "lucide-react";
import { FLAG_LABELS } from "@/shared/lib/constants";
import { Button } from "@/shared/ui";
import type { ReviewDecision } from "../hooks";

interface FlagConfirmationProps {
  decision: ReviewDecision;
}

export function FlagConfirmation({ decision }: FlagConfirmationProps) {
  const { evidence, isSaving, cancel, confirmWithFlags } = decision;
  const flagNames = evidence.flags.map((flag) => FLAG_LABELS[flag]).join(", ");

  return (
    <div className="flex flex-col gap-3">
      <p className="flex items-start gap-2 rounded-xl bg-red-50 p-3 text-base text-red-900 ring-1 ring-inset ring-red-600/20 md:text-sm">
        <ShieldAlert className="mt-0.5 h-[18px] w-[18px] shrink-0 text-red-700" aria-hidden />
        <span>
          {`Esta evidencia tiene advertencias: ${flagNames}. ¿Confirmas que es válida de todos modos?`}
        </span>
      </p>

      <div className="flex items-center justify-end gap-3">
        <Button variant="secondary" disabled={isSaving} onClick={cancel}>
          Volver
        </Button>
        <Button className="flex-1 sm:flex-none" disabled={isSaving} onClick={confirmWithFlags}>
          {isSaving && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
          {isSaving ? "Confirmando…" : "Confirmar de todos modos"}
        </Button>
      </div>
    </div>
  );
}
