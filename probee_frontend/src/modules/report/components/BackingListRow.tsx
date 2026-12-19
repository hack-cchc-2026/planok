import { CheckCircle2 } from "lucide-react";

import type { BackingEvidence } from "@/types";

import { describeVerification } from "../lib";

interface BackingListRowProps {
  backingEvidence: BackingEvidence;
}

export function BackingListRow({ backingEvidence }: BackingListRowProps) {
  return (
    <li className="flex items-start gap-2 py-2 print:py-1">
      <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" aria-hidden />
      <div className="flex min-w-0 flex-col">
        <p className="text-base font-medium text-content-strong print:text-[11px] md:text-sm">
          {backingEvidence.workItemName}
        </p>
        <p className="text-base text-content-muted print:text-[10px] md:text-sm">
          {describeVerification(backingEvidence)}
        </p>
      </div>
    </li>
  );
}
