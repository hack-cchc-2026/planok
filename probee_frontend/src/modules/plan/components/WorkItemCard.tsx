import { CalendarDays, ListChecks, ShieldAlert, Weight } from "lucide-react";

import { FLAG_LABELS } from "@/shared/lib/constants";
import { formatShortDate } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";
import { Badge, StatusChip } from "@/shared/ui";
import type { Evidence, WorkItem, WorkItemStatus } from "@/types";

import { describeDueDate } from "../lib";
import { EvidenceThumbnail } from "./EvidenceThumbnail";

interface WorkItemCardProps {
  workItem: WorkItem;
  status: WorkItemStatus;
  evidence: Evidence | undefined;
  simulatedToday: string;
  isSelected: boolean;
  onSelect: (workItemId: string) => void;
}

export function WorkItemCard({
  workItem,
  status,
  evidence,
  simulatedToday,
  isSelected,
  onSelect,
}: WorkItemCardProps) {
  const due = describeDueDate(workItem.plannedDate, simulatedToday);
  const isDueWarning = due.isOverdue && status !== "cumplida";

  return (
    <li>
      <button
        type="button"
        onClick={() => onSelect(workItem.id)}
        aria-pressed={isSelected}
        className={cn(
          "flex w-full flex-col gap-3 rounded-xl border bg-surface p-4 text-left transition-[border-color,box-shadow] duration-150 hover:border-accent/40",
          isSelected
            ? "border-accent shadow-raised ring-1 ring-accent/30"
            : "border-line/[0.1] shadow-card",
        )}
      >
        <div className="flex items-start justify-between gap-3">
          <div className="flex min-w-0 flex-col gap-0.5">
            <p className="text-xs font-semibold text-content-faint">{workItem.id}</p>
            <p className="text-base font-semibold leading-snug text-content-strong">
              {workItem.name}
            </p>
          </div>

          <StatusChip status={status} />
        </div>

        <dl className="flex flex-wrap gap-x-4 gap-y-1.5 text-sm text-content-muted">
          <div className="flex items-center gap-1.5">
            <dt className="sr-only">Fecha del plan</dt>
            <CalendarDays className="h-4 w-4" aria-hidden />
            <dd className={cn(isDueWarning && "font-semibold text-red-700")}>
              {status === "cumplida"
                ? `Plan: ${formatShortDate(workItem.plannedDate)}`
                : `${formatShortDate(workItem.plannedDate)} · ${due.label}`}
            </dd>
          </div>

          <div className="flex items-center gap-1.5">
            <dt className="sr-only">Peso en el avance</dt>
            <Weight className="h-4 w-4" aria-hidden />
            <dd>{`${workItem.weightPct} % del avance`}</dd>
          </div>

          <div className="flex items-center gap-1.5">
            <dt className="sr-only">Criterios de calidad</dt>
            <ListChecks className="h-4 w-4" aria-hidden />
            <dd>{`${workItem.criteria.length} criterios`}</dd>
          </div>
        </dl>

        {evidence && (
          <div className="flex items-center gap-3 rounded-lg bg-canvas p-2.5">
            <EvidenceThumbnail evidence={evidence} workItemName={workItem.name} />

            <div className="flex min-w-0 flex-col gap-1.5">
              <p className="text-sm text-content">
                {`Evidencia de ${evidence.auditor}`}
              </p>

              {evidence.flags.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {evidence.flags.map((flag) => (
                    <Badge
                      key={flag}
                      tone="danger"
                      icon={<ShieldAlert className="h-3.5 w-3.5" aria-hidden />}
                    >
                      {FLAG_LABELS[flag]}
                    </Badge>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </button>
    </li>
  );
}
