import { ShieldAlert } from "lucide-react";

import { FLAG_LABELS } from "@/shared/lib/constants";
import { formatShortDate } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";
import { StatusChip } from "@/shared/ui";
import type { Evidence, WorkItem, WorkItemStatus, WorkItemStatusNote } from "@/types";

import { describeDueDate } from "../../lib";

interface KanbanCardProps {
  workItem: WorkItem;
  status: WorkItemStatus;
  statusNotes?: readonly WorkItemStatusNote[];
  zoneName: string;
  evidence: Evidence | undefined;
  simulatedToday: string;
  onOpen: (workItemId: string) => void;
}

export function KanbanCard({
  workItem,
  status,
  statusNotes,
  zoneName,
  evidence,
  simulatedToday,
  onOpen,
}: KanbanCardProps) {
  const due = describeDueDate(workItem.plannedDate, simulatedToday);
  const isOverdue = due.isOverdue && status !== "cumplida";
  const firstFlag = evidence?.flags[0];

  return (
    <button
      type="button"
      onClick={() => onOpen(workItem.id)}
      aria-label={`Ver ${workItem.name} en el plano`}
      className="group relative flex w-full flex-col gap-2 rounded-2xl border border-line/10 bg-panel/60 p-3.5 text-left shadow-card outline-none transition-[transform,border-color] duration-150 hover:-translate-y-0.5 hover:border-line/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
    >
      <div className="flex items-start justify-between gap-3">
        <h3 className="min-w-0 truncate text-sm font-bold tracking-tight text-content-strong">
          {workItem.id}
        </h3>

        <StatusChip status={status} notes={statusNotes} />
      </div>

      <p className="line-clamp-2 text-sm text-content-muted">{workItem.name}</p>

      {firstFlag && (
        <span className="inline-flex w-fit items-center gap-1.5 rounded-full bg-red-50 px-2 py-0.5 text-xs font-medium text-red-800 ring-1 ring-inset ring-red-600/25">
          <ShieldAlert className="h-3.5 w-3.5" aria-hidden />
          {FLAG_LABELS[firstFlag]}
        </span>
      )}

      <div className="flex items-center justify-between gap-2 pt-0.5">
        <span className={cn("text-xs", isOverdue ? "font-semibold text-red-700" : "text-content-faint")}>
          {`${formatShortDate(workItem.plannedDate)} · ${status === "cumplida" ? "En plan" : due.label}`}
        </span>

        <span className="truncate text-xs text-content-faint">{zoneName}</span>
      </div>
    </button>
  );
}
