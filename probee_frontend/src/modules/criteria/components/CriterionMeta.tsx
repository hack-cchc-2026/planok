import { Sparkles } from "lucide-react";

import { cn } from "@/shared/lib/utils";
import type { CriteriaProposal } from "@/types";

import { DISCIPLINE_LABELS, METHOD_LABELS, STATUS_LABELS } from "../lib";
import { DISCIPLINE_COLORS, STATUS_STYLES } from "./criteria-styles";

export function DisciplineChip({ proposal }: { proposal: CriteriaProposal }) {
  return (
    <span className="inline-flex items-center gap-1.5 whitespace-nowrap text-base text-content md:text-sm">
      <span aria-hidden className="h-2 w-2 shrink-0 rounded-full" style={{ backgroundColor: DISCIPLINE_COLORS[proposal.discipline] }} />
      {DISCIPLINE_LABELS[proposal.discipline]}
    </span>
  );
}

export function SourceInfo({ proposal }: { proposal: CriteriaProposal }) {
  return (
    <span className="flex min-w-0 flex-col gap-0.5">
      <span className="truncate text-base text-content md:text-sm" title={proposal.sourceRef}>{proposal.sourceRef}</span>
      <span className="inline-flex items-center gap-1 text-sm text-content-faint">
        {proposal.method === "modelo" && <Sparkles className="h-3.5 w-3.5" aria-hidden />}
        {METHOD_LABELS[proposal.method]}
      </span>
    </span>
  );
}

export function StatusBadge({ proposal }: { proposal: CriteriaProposal }) {
  return (
    <span className={cn("inline-flex whitespace-nowrap rounded-full px-2.5 py-0.5 text-sm font-medium ring-1 ring-inset", STATUS_STYLES[proposal.status])}>
      {STATUS_LABELS[proposal.status]}
    </span>
  );
}
