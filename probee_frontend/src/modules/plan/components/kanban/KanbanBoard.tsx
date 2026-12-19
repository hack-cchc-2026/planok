import type { Evidence, WorkItem, WorkItemStatus, WorkItemStatusNote, Zone } from "@/types";

import { STATUS_FILTER_ORDER } from "@/shared/lib/work-item-filters";
import { KanbanColumn } from "./KanbanColumn";

interface KanbanBoardProps {
  workItems: WorkItem[];
  statuses: Record<string, WorkItemStatus>;
  statusNotes: Record<string, WorkItemStatusNote[]>;
  zones: Zone[];
  latestEvidences: Record<string, Evidence>;
  visibleStatus: WorkItemStatus | null;
  simulatedToday: string;
  onOpen: (workItemId: string) => void;
}

export function KanbanBoard({
  workItems,
  statuses,
  statusNotes,
  zones,
  latestEvidences,
  visibleStatus,
  simulatedToday,
  onOpen,
}: KanbanBoardProps) {
  const zoneNames = new Map(zones.map((zone) => [zone.id, zone.name]));
  const columnStatuses = visibleStatus ? [visibleStatus] : STATUS_FILTER_ORDER;

  return (
    <div className="scrollbar-thin flex min-h-0 flex-1 items-stretch gap-3 overflow-x-auto pb-4">
      {columnStatuses.map((status) => (
        <KanbanColumn
          key={status}
          status={status}
          workItems={workItems.filter((workItem) => (statuses[workItem.id] ?? "pendiente") === status)}
          statusNotes={statusNotes}
          zoneNames={zoneNames}
          latestEvidences={latestEvidences}
          simulatedToday={simulatedToday}
          onOpen={onOpen}
        />
      ))}
    </div>
  );
}
