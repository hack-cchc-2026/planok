"use client";

import { SearchIcon, SidebarToggleIcon } from "@/shared/ui/icons";
import type { WorkItemStatus, Zone } from "@/types";

import type { PlanSort, PlanViewMode } from "../../lib";
import { PlanSortPopover } from "./PlanSortPopover";
import { PlanStatusFilter } from "./PlanStatusFilter";
import { PlanViewToggle } from "./PlanViewToggle";
import { PlanZoneSelect } from "./PlanZoneSelect";

interface PlanToolbarProps {
  zones: Zone[];
  query: string;
  zoneId: string | null;
  status: WorkItemStatus | null;
  sort: PlanSort;
  view: PlanViewMode;
  isSidebarHidden: boolean;
  onQueryChange: (query: string) => void;
  onZoneChange: (zoneId: string | null) => void;
  onStatusChange: (status: WorkItemStatus | null) => void;
  onSortChange: (sort: PlanSort) => void;
  onViewChange: (view: PlanViewMode) => void;
  onShowSidebar: () => void;
}

export function PlanToolbar({
  zones,
  query,
  zoneId,
  status,
  sort,
  view,
  isSidebarHidden,
  onQueryChange,
  onZoneChange,
  onStatusChange,
  onSortChange,
  onViewChange,
  onShowSidebar,
}: PlanToolbarProps) {
  return (
    <header className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center sm:justify-between">
      <div className="flex items-center gap-2">
        {isSidebarHidden && (
          <button
            type="button"
            onClick={onShowSidebar}
            aria-label="Mostrar el panel de planos"
            className="hidden h-11 w-11 shrink-0 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:flex"
          >
            <SidebarToggleIcon className="h-[18px] w-[18px]" />
          </button>
        )}

        <div className="relative min-w-0 flex-1 sm:max-w-sm">
          <SearchIcon className="pointer-events-none absolute left-3.5 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-content-faint" />

          <input
            type="search"
            value={query}
            onChange={(event) => onQueryChange(event.target.value)}
            placeholder="Buscar partida…"
            aria-label="Buscar partida por código o nombre"
            className="h-11 w-full rounded-full border border-line/15 bg-elevated pl-11 pr-4 text-sm text-content-strong shadow-sm outline-none transition placeholder:text-content-faint focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30"
          />
        </div>

        <div className="shrink-0 sm:hidden">
          <PlanViewToggle view={view} onChange={onViewChange} />
        </div>
      </div>

      <div className="flex items-center gap-2 sm:shrink-0">
        <PlanZoneSelect zones={zones} selectedZoneId={zoneId} onChange={onZoneChange} />
        <PlanStatusFilter selectedStatus={status} onChange={onStatusChange} />
        <PlanSortPopover sort={sort} onChange={onSortChange} />

        <div className="hidden sm:block">
          <PlanViewToggle view={view} onChange={onViewChange} />
        </div>
      </div>
    </header>
  );
}
