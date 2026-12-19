import { AlertTriangle, CheckCircle2, ShieldAlert, type LucideIcon } from "lucide-react";

import { cn } from "@/shared/lib/utils";
import { Badge, EmptyState } from "@/shared/ui";
import type { ReportFinding, ReportFindingKind } from "@/types";

import { describeFinding } from "../lib";
import { ReportSection } from "./ReportSection";

const FINDING_ICONS: Record<ReportFindingKind, LucideIcon> = {
  advertencia: ShieldAlert,
  observada: AlertTriangle,
};

const FINDING_ICON_CLASSES: Record<ReportFindingKind, string> = {
  advertencia: "bg-red-50 text-red-700 ring-red-600/20",
  observada: "bg-amber-50 text-amber-800 ring-amber-600/25",
};

interface ReportFindingsProps {
  findings: ReportFinding[];
}

export function ReportFindings({ findings }: ReportFindingsProps) {
  return (
    <ReportSection
      title="Hallazgos"
      description="Detectados con reglas fijas. Una persona decide."
      action={<Badge tone={findings.length > 0 ? "danger" : "success"}>{`${findings.length}`}</Badge>}
    >
      {findings.length === 0
        ? (
            <EmptyState icon={CheckCircle2} title="Sin hallazgos" message="Las evidencias no tienen alertas." />
          )
        : (
            <ul className="flex flex-col divide-y divide-line/[0.07]">
              {findings.map((finding) => {
                const Icon = FINDING_ICONS[finding.kind];

                return (
                  <li
                    key={`${finding.evidenceId}-${finding.flag ?? finding.kind}`}
                    className="flex items-start gap-3 py-2.5 print:gap-2 print:py-1.5"
                  >
                    <span
                      className={cn(
                        "flex h-9 w-9 shrink-0 items-center justify-center rounded-lg ring-1 ring-inset print:h-6 print:w-6",
                        FINDING_ICON_CLASSES[finding.kind],
                      )}
                    >
                      <Icon className="h-[18px] w-[18px] print:h-3.5 print:w-3.5" aria-hidden />
                    </span>
                    <div className="flex min-w-0 flex-col gap-0.5">
                      <p className="text-base font-semibold text-content-strong print:text-xs md:text-sm">
                        {describeFinding(finding)}
                      </p>
                      <p className="text-base text-content-muted print:text-[11px] md:text-sm">
                        {finding.explanation}
                      </p>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
    </ReportSection>
  );
}
