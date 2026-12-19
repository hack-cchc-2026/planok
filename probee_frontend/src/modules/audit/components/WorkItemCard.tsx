import { CalendarDays, MapPinned } from "lucide-react";

import { formatShortDate } from "@/shared/lib/format";
import { StatusChip } from "@/shared/ui";
import type { WorkItem, WorkItemStatus, WorkItemStatusNote } from "@/types";

interface WorkItemCardProps {
  workItem: WorkItem;
  zoneName: string;
  status: WorkItemStatus;
  statusNotes?: readonly WorkItemStatusNote[];
  onSelect: (workItemId: string) => void;
}

export function WorkItemCard({ workItem, zoneName, status, statusNotes, onSelect }: WorkItemCardProps) {
  return (
    <button
      type="button"
      onClick={() => onSelect(workItem.id)}
      className="flex min-h-[8.5rem] w-full flex-col gap-3 rounded-2xl border border-line/[0.08] bg-surface p-4 text-left shadow-card outline-none transition-[transform,box-shadow] duration-150 hover:-translate-y-0.5 hover:shadow-raised focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
    >
      <span className="flex items-start justify-between gap-3">
        <span className="text-base font-semibold text-content-strong">{workItem.id}</span>
        <StatusChip status={status} notes={statusNotes} />
      </span>
      <span className="line-clamp-2 text-base font-medium text-content-strong md:text-sm">
        {workItem.name}
      </span>
      <span className="mt-auto flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-content-muted">
        <span className="flex items-center gap-1.5">
          <MapPinned className="h-4 w-4 shrink-0" aria-hidden />
          {zoneName}
        </span>
        <span className="flex items-center gap-1.5">
          <CalendarDays className="h-4 w-4 shrink-0" aria-hidden />
          {formatShortDate(workItem.plannedDate)}
        </span>
      </span>
    </button>
  );
}
