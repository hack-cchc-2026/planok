import { AlertTriangle, CheckCircle2, Clock3, ShieldAlert, type LucideIcon } from "lucide-react";

import { cn } from "@/shared/lib/utils";
import { Badge, Card, CardHeader, EmptyState } from "@/shared/ui";

import type { Finding, FindingKind } from "../lib";

const FINDING_ICONS: Record<FindingKind, LucideIcon> = {
  flag: ShieldAlert,
  observed: AlertTriangle,
  late: Clock3,
};

const FINDING_ICON_CLASSES: Record<FindingKind, string> = {
  flag: "bg-red-50 text-red-700 ring-red-600/20",
  observed: "bg-amber-50 text-amber-800 ring-amber-600/25",
  late: "bg-slate-100 text-slate-700 ring-slate-500/20",
};

interface FindingsCardProps {
  findings: Finding[];
}

export function FindingsCard({ findings }: FindingsCardProps) {
  return (
    <Card className="flex flex-col">
      <CardHeader
        title="Hallazgos del sistema"
        description="Detectados con reglas fijas. Una persona decide."
        action={<Badge tone={findings.length > 0 ? "danger" : "success"}>{`${findings.length}`}</Badge>}
      />

      {findings.length === 0
        ? (
            <EmptyState icon={CheckCircle2} title="Sin hallazgos" message="Las evidencias no tienen alertas." />
          )
        : (
            <ul className="flex flex-col divide-y divide-line/[0.07] px-5 pb-2 pt-2">
              {findings.map((finding) => {
                const Icon = FINDING_ICONS[finding.kind];

                return (
                  <li key={finding.id} className="flex items-start gap-3 py-3">
                    <span className={cn("flex h-9 w-9 shrink-0 items-center justify-center rounded-lg ring-1 ring-inset", FINDING_ICON_CLASSES[finding.kind])}>
                      <Icon className="h-[18px] w-[18px]" aria-hidden />
                    </span>

                    <div className="flex min-w-0 flex-col gap-0.5">
                      <p className="text-sm font-semibold text-content-strong">{finding.title}</p>
                      <p className="text-sm text-content-muted">{finding.detail}</p>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
    </Card>
  );
}
