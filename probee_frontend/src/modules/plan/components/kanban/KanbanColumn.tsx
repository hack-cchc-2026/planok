import { WORK_ITEM_STATUS_LABELS } from "@/shared/lib/constants";
import type { Evidence, WorkItem, WorkItemStatus, WorkItemStatusNote } from "@/types";

import { KanbanCard } from "./KanbanCard";

interface KanbanColumnProps {
  status: WorkItemStatus;
  workItems: WorkItem[];
  statusNotes: Record<string, WorkItemStatusNote[]>;
  zoneNames: ReadonlyMap<string, string>;
  latestEvidences: Record<string, Evidence>;
  simulatedToday: string;
  onOpen: (workItemId: string) => void;
}

export function KanbanColumn({
  status,
  workItems,
  statusNotes,
  zoneNames,
  latestEvidences,
  simulatedToday,
  onOpen,
}: KanbanColumnProps) {
  const label = WORK_ITEM_STATUS_LABELS[status];

  return (
    <section
      aria-label={`${label} (${workItems.length})`}
      className="flex min-h-0 w-80 shrink-0 flex-col gap-2.5 rounded-xl border border-line/10 bg-panel/40 p-2.5"
    >
      <header className="flex items-center justify-between gap-2 px-1">
        <h3 className="text-[13px] font-semibold text-content-strong">{label}</h3>

        <span className="tabular inline-flex min-w-[1.5rem] items-center justify-center rounded-full bg-hover/[0.06] px-1.5 py-0.5 text-[11px] font-semibold text-content-muted">
          {workItems.length}
        </span>
      </header>

      <div className="scrollbar-subtle flex min-h-0 flex-1 flex-col items-stretch gap-2 overflow-y-auto">
        {workItems.length === 0
          ? <p className="px-1 py-6 text-center text-[11px] text-content-faint">Sin partidas</p>
          : workItems.map((workItem) => (
              <KanbanCard
                key={workItem.id}
                workItem={workItem}
                status={status}
                statusNotes={statusNotes[workItem.id]}
                zoneName={zoneNames.get(workItem.zoneId) ?? ""}
                evidence={latestEvidences[workItem.id]}
                simulatedToday={simulatedToday}
                onOpen={onOpen}
              />
            ))}
      </div>
    </section>
  );
}
