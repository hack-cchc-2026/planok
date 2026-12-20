import { Check, Pencil, X } from "lucide-react";

import { cn } from "@/shared/lib/utils";
import type { CriteriaProposal } from "@/types";

import { canAccept, canDiscard } from "../lib";
import { ICON_ACTION_CLASS } from "./criteria-styles";

interface CriterionActionsProps {
  proposal: CriteriaProposal;
  isBusy: boolean;
  onAccept: (ids: string[]) => void;
  onDiscard: (ids: string[]) => void;
  onEdit: (proposal: CriteriaProposal) => void;
}

export function CriterionActions({ proposal, isBusy, onAccept, onDiscard, onEdit }: CriterionActionsProps) {
  return (
    <div className="flex items-center justify-end gap-0.5">
      {canAccept(proposal) && (
        <button
          type="button"
          disabled={isBusy}
          title="Aceptar"
          aria-label={`Aceptar «${proposal.text}»`}
          onClick={() => onAccept([proposal.id])}
          className={cn(ICON_ACTION_CLASS, "hover:bg-emerald-50 hover:text-emerald-700")}
        >
          <Check className="h-[18px] w-[18px]" aria-hidden />
        </button>
      )}
      {proposal.status === "propuesto" && (
        <button
          type="button"
          disabled={isBusy}
          title="Editar"
          aria-label={`Editar «${proposal.text}»`}
          onClick={() => onEdit(proposal)}
          className={cn(ICON_ACTION_CLASS, "hover:text-content-strong")}
        >
          <Pencil className="h-4 w-4" aria-hidden />
        </button>
      )}
      {canDiscard(proposal) && (
        <button
          type="button"
          disabled={isBusy}
          title="Descartar"
          aria-label={`Descartar «${proposal.text}»`}
          onClick={() => onDiscard([proposal.id])}
          className={cn(ICON_ACTION_CLASS, "hover:bg-red-50 hover:text-red-700")}
        >
          <X className="h-[18px] w-[18px]" aria-hidden />
        </button>
      )}
    </div>
  );
}
