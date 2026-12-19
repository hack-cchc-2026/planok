"use client";

import { SearchX } from "lucide-react";
import { useMemo, useState } from "react";

import {
  DEFAULT_WORK_ITEM_SORT,
  filterWorkItems,
  sortWorkItems,
  type WorkItemSort,
} from "@/shared/lib/work-item-filters";
import { EmptyState } from "@/shared/ui";
import { SearchField, SortPopover, StatusFilter, ZoneSelect } from "@/shared/ui/work-item-toolbar";
import type { WorkItem, WorkItemStatus, WorkItemStatusNote, Zone } from "@/types";

import { WorkItemCard } from "./WorkItemCard";

interface WorkItemPickerProps {
  zones: Zone[];
  workItems: WorkItem[];
  statuses: Record<string, WorkItemStatus>;
  statusNotes: Record<string, WorkItemStatusNote[]>;
  onSelect: (workItemId: string) => void;
}

export function WorkItemPicker({ zones, workItems, statuses, statusNotes, onSelect }: WorkItemPickerProps) {
  const [query, setQuery] = useState("");
  const [zoneId, setZoneId] = useState<string | null>(null);
  const [status, setStatus] = useState<WorkItemStatus | null>(null);
  const [sort, setSort] = useState<WorkItemSort>(DEFAULT_WORK_ITEM_SORT);

  const visibleWorkItems = useMemo(
    () => sortWorkItems(filterWorkItems(workItems, statuses, { query, zoneId, status }), sort),
    [workItems, statuses, query, zoneId, status, sort],
  );
  const zoneNames = useMemo(
    () => new Map(zones.map((zone) => [zone.id, zone.name])),
    [zones],
  );

  return (
    <div className="flex flex-col gap-4">
      <header className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center sm:justify-between">
        <SearchField value={query} onChange={setQuery} />
        <div className="flex items-center gap-2 sm:shrink-0">
          <ZoneSelect zones={zones} selectedZoneId={zoneId} onChange={setZoneId} />
          <StatusFilter selectedStatus={status} onChange={setStatus} />
          <SortPopover sort={sort} onChange={setSort} />
        </div>
      </header>
      {visibleWorkItems.length === 0
        ? (
            <EmptyState
              icon={SearchX}
              title="No hay partidas"
              message="Ninguna partida coincide con la búsqueda o los filtros."
            />
          )
        : (
            <ul className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {visibleWorkItems.map((workItem) => (
                <li key={workItem.id} className="flex">
                  <WorkItemCard
                    workItem={workItem}
                    zoneName={(workItem.zoneId && zoneNames.get(workItem.zoneId)) || "Sin recinto"}
                    status={statuses[workItem.id] ?? "pendiente"}
                    statusNotes={statusNotes[workItem.id]}
                    onSelect={onSelect}
                  />
                </li>
              ))}
            </ul>
          )}
    </div>
  );
}
