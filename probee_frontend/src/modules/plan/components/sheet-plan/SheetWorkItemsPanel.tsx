import { ChevronRight, Inbox, X } from "lucide-react";

import { STATUS_TONE_HEX, WORK_ITEM_STATUS_TONES } from "@/shared/lib/constants";
import { formatLevel } from "@/shared/lib/work-item-filters";
import { Card, StatusChip } from "@/shared/ui";
import type { WorkItem, WorkItemStatus, WorkItemStatusNote, Zone } from "@/types";

interface SheetWorkItemsPanelProps {
  level: number | null;
  floorCount: number;
  doneCount: number;
  lateCount: number;
  selectedZone: Zone | null;
  emptyMessage: string | null;
  workItems: WorkItem[];
  zoneNames: Record<string, string>;
  statuses: Record<string, WorkItemStatus>;
  statusNotes: Record<string, WorkItemStatusNote[]>;
  onClearZone: () => void;
  onOpenWorkItem: (workItemId: string) => void;
}

export function SheetWorkItemsPanel({
  level,
  floorCount,
  doneCount,
  lateCount,
  selectedZone,
  emptyMessage,
  workItems,
  zoneNames,
  statuses,
  statusNotes,
  onClearZone,
  onOpenWorkItem,
}: SheetWorkItemsPanelProps) {
  return (
    <Card className="flex min-h-0 flex-col xl:max-h-[75vh]">
      <div className="flex flex-col gap-3 border-b border-line/[0.07] px-4 py-4">
        <div className="flex items-start justify-between gap-2">
          <div className="flex min-w-0 flex-col gap-0.5">
            <h3 className="text-base font-semibold text-content-strong">
              {level === null ? "Partidas de la lámina" : `Partidas del ${formatLevel(level).toLowerCase()}`}
            </h3>
            {selectedZone && <p className="truncate text-sm text-content-muted">{`En ${selectedZone.name}`}</p>}
          </div>
          {selectedZone && (
            <button
              type="button"
              onClick={onClearZone}
              className="-mr-1 flex min-h-11 shrink-0 items-center gap-1 rounded-lg px-2 text-sm font-medium text-content-muted outline-none hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent md:min-h-9"
            >
              <X className="h-4 w-4" aria-hidden />
              Ver todas
            </button>
          )}
        </div>
        <dl className="grid grid-cols-3 gap-2">
          {[
            { label: "Partidas", value: floorCount, tone: "text-content-strong" },
            { label: "Cumplidas", value: doneCount, tone: "text-emerald-700" },
            { label: "Atrasadas", value: lateCount, tone: lateCount > 0 ? "text-red-700" : "text-content-strong" },
          ].map((metric) => (
            <div key={metric.label} className="flex flex-col gap-0.5 rounded-lg bg-canvas px-2.5 py-2">
              <dt className="text-sm text-content-muted">{metric.label}</dt>
              <dd className={`tabular text-lg font-semibold ${metric.tone}`}>{metric.value}</dd>
            </div>
          ))}
        </dl>
      </div>
      {emptyMessage
        ? (
            <div className="flex flex-col items-center gap-3 px-6 py-10 text-center">
              <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-canvas text-content-muted ring-1 ring-inset ring-line/10">
                <Inbox className="h-5 w-5" aria-hidden />
              </span>
              <p className="max-w-xs text-base text-content-muted md:text-sm">{emptyMessage}</p>
            </div>
          )
        : (
            <ul className="flex min-h-0 flex-1 flex-col gap-2 p-3 xl:overflow-y-auto">
              {workItems.map((workItem) => {
                const status = statuses[workItem.id] ?? "pendiente";

                return (
                  <li key={workItem.id}>
                    <button
                      type="button"
                      onClick={() => onOpenWorkItem(workItem.id)}
                      className="group relative flex w-full items-center gap-3 overflow-hidden rounded-xl border border-line/[0.08] bg-surface py-3 pl-4 pr-3 text-left outline-none transition-[border-color,box-shadow] duration-150 hover:border-line/20 hover:shadow-card focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                    >
                      <span
                        aria-hidden
                        className="absolute inset-y-0 left-0 w-1"
                        style={{ backgroundColor: STATUS_TONE_HEX[WORK_ITEM_STATUS_TONES[status]] }}
                      />
                      <span className="flex min-w-0 flex-1 flex-col gap-1.5">
                        <span className="text-base font-semibold leading-snug text-content-strong md:text-sm">{workItem.name}</span>
                        <span className="flex flex-wrap items-center gap-2 text-sm text-content-muted">
                          <span className="tabular">{workItem.edtCode ?? workItem.id}</span>
                          <span aria-hidden className="text-content-faint">·</span>
                          <span className="min-w-0 truncate">
                            {workItem.zoneId ? zoneNames[workItem.zoneId] ?? "Recinto" : "Todo el piso"}
                          </span>
                          <StatusChip status={status} notes={statusNotes[workItem.id]} />
                        </span>
                      </span>
                      <ChevronRight className="h-4 w-4 shrink-0 text-content-faint transition-colors group-hover:text-content-muted" aria-hidden />
                    </button>
                  </li>
                );
              })}
            </ul>
          )}
    </Card>
  );
}
