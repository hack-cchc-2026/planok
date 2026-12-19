"use client";

import { SidebarToggleIcon } from "@/shared/ui/icons";
import { SearchField, SortPopover, StatusFilter, ZoneSelect } from "@/shared/ui/work-item-toolbar";
import type { WorkItemStatus, Zone } from "@/types";


import type { WorkItemSort } from "@/shared/lib/work-item-filters";

import type { PlanViewMode } from "../../lib";
import { PlanViewToggle } from "./PlanViewToggle";

interface PlanToolbarProps {
  zones: Zone[];
  query: string;
  zoneId: string | null;
  status: WorkItemStatus | null;
  sort: WorkItemSort;
  view: PlanViewMode;
  isSidebarHidden: boolean;
  onQueryChange: (query: string) => void;
  onZoneChange: (zoneId: string | null) => void;
  onStatusChange: (status: WorkItemStatus | null) => void;
  onSortChange: (sort: WorkItemSort) => void;
  onViewChange: (view: PlanViewMode) => void;
  onShowSidebar: () => void;
  onOpenTree: () => void;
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
  onOpenTree,
}: PlanToolbarProps) {
  return (
    <header className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center sm:justify-between">
      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={onOpenTree}
          aria-label="Abrir el panel de planos"
          className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:hidden"
        >
          <SidebarToggleIcon className="h-[18px] w-[18px]" />
        </button>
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

        <SearchField value={query} onChange={onQueryChange} />
        <div className="shrink-0 sm:hidden">
          <PlanViewToggle view={view} onChange={onViewChange} />
        </div>
      </div>

      <div className="flex items-center gap-2 sm:shrink-0">
        <ZoneSelect zones={zones} selectedZoneId={zoneId} onChange={onZoneChange} />
        <StatusFilter selectedStatus={status} onChange={onStatusChange} />
        <SortPopover sort={sort} onChange={onSortChange} />

        <div className="hidden sm:block">
          <PlanViewToggle view={view} onChange={onViewChange} />
        </div>
      </div>
    </header>
  );
}
