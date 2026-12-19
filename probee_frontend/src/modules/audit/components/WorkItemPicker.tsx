"use client";

import { Search } from "lucide-react";
import { useMemo, useState } from "react";

import { formatShortDate } from "@/shared/lib/format";
import { EmptyState, StatusChip } from "@/shared/ui";
import type { WorkItem, WorkItemStatus, Zone } from "@/types";

import { groupWorkItemsByZone } from "../lib";

interface WorkItemPickerProps {
  zones: Zone[];
  workItems: WorkItem[];
  statuses: Record<string, WorkItemStatus>;
  onSelect: (workItemId: string) => void;
}

export function WorkItemPicker({ zones, workItems, statuses, onSelect }: WorkItemPickerProps) {
  const [query, setQuery] = useState("");
  const groups = useMemo(
    () => groupWorkItemsByZone(zones, workItems, query),
    [zones, workItems, query],
  );

  if (workItems.length === 0) {
    return (
      <EmptyState
        icon={Search}
        title="No hay partidas"
        message="Cuando el proyecto tenga partidas, podrás elegirlas aquí."
      />
    );
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="relative">
        <label htmlFor="work-item-search" className="sr-only">
          Buscar partida
        </label>
        <Search
          className="pointer-events-none absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-content-muted"
          aria-hidden
        />
        <input
          id="work-item-search"
          type="search"
          value={query}
          placeholder="Buscar partida"
          onChange={(event) => setQuery(event.target.value)}
          className="min-h-12 w-full rounded-xl border border-line/15 bg-surface pl-10 pr-3 text-base text-content-strong focus-visible:outline-2 focus-visible:outline-accent md:text-sm"
        />
      </div>
      {groups.length === 0 && (
        <p className="py-6 text-center text-base text-content-muted md:text-sm">
          Ninguna partida coincide con la búsqueda.
        </p>
      )}
      {groups.map((group) => (
        <section key={group.zone.id} aria-label={group.zone.name} className="flex flex-col gap-2">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-content-muted">
            {group.zone.name}
          </h2>
          <ul className="flex flex-col gap-2">
            {group.workItems.map((workItem) => (
              <li key={workItem.id}>
                <button
                  type="button"
                  onClick={() => onSelect(workItem.id)}
                  className="flex min-h-14 w-full items-center justify-between gap-3 rounded-xl border border-line/10 bg-surface px-4 py-2 text-left hover:bg-hover/[0.04] focus-visible:outline-2 focus-visible:outline-accent"
                >
                  <span className="flex min-w-0 flex-col">
                    <span className="truncate text-base font-semibold text-content-strong md:text-sm">
                      {workItem.name}
                    </span>
                    <span className="text-sm text-content-muted">
                      {`${workItem.id} · Plan ${formatShortDate(workItem.plannedDate)}`}
                    </span>
                  </span>
                  <StatusChip status={statuses[workItem.id] ?? "pendiente"} />
                </button>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
