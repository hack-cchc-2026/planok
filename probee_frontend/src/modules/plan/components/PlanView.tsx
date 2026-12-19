"use client";

import { Map } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { SecondarySidebarPortal } from "@/shared/lib/layout";
import { EmptyState, ErrorState, PageSkeleton } from "@/shared/ui";

import { usePlanControls, usePlanData } from "../hooks";
import {
  buildPlanTree,
  filterWorkItems,
  findLatestEvidences,
  sortWorkItems,
} from "../lib";
import { KanbanBoard } from "./kanban/KanbanBoard";
import { PlanMapView } from "./PlanMapView";
import { PlanSidebar } from "./plan-sidebar/PlanSidebar";
import { PlanToolbar } from "./plan-toolbar/PlanToolbar";

export function PlanView() {
  const { data, error, isLoading, reload } = usePlanData();
  const controls = usePlanControls();
  const [selectedWorkItemId, setSelectedWorkItemId] = useState<string | null>(null);
  const requestedWorkItemId = useSearchParams().get("workItem");
  const { setZoneId, setView } = controls;

  const latestEvidences = useMemo(
    () => findLatestEvidences(data?.evidences ?? []),
    [data],
  );

  useEffect(() => {
    const requestedWorkItem = data?.overview.workItems.find(
      (workItem) => workItem.id === requestedWorkItemId,
    );

    if (!requestedWorkItem)
      return;

    setZoneId(requestedWorkItem.zoneId);
    setSelectedWorkItemId(requestedWorkItem.id);
    setView("plan");
  }, [data, requestedWorkItemId, setZoneId, setView]);

  const tree = useMemo(
    () => (data
      ? buildPlanTree(
          data.overview.project.name,
          data.overview.zones,
          data.overview.workItems,
          data.dashboard.statuses,
        )
      : null),
    [data],
  );

  const filters = useMemo(
    () => ({ query: controls.query, zoneId: controls.zoneId, status: controls.status }),
    [controls.query, controls.zoneId, controls.status],
  );

  const matchingWorkItems = useMemo(
    () => (data ? filterWorkItems(data.overview.workItems, data.dashboard.statuses, filters) : []),
    [data, filters],
  );

  const sortedWorkItems = useMemo(
    () => sortWorkItems(matchingWorkItems, controls.sort),
    [matchingWorkItems, controls.sort],
  );

  const hasActiveFilters = controls.query.trim() !== "" || controls.status !== null;

  const visibleWorkItemIds = useMemo(
    () => (hasActiveFilters ? new Set(matchingWorkItems.map((workItem) => workItem.id)) : null),
    [hasActiveFilters, matchingWorkItems],
  );

  if (isLoading)
    return <PageSkeleton />;

  if (error)
    return <ErrorState message={error} onRetry={reload} />;

  if (!data || !tree || data.overview.zones.length === 0) {
    return (
      <EmptyState
        icon={Map}
        title="Todavía no hay recintos"
        message="Cuando se cargue el proyecto, el plano aparecerá aquí."
      />
    );
  }

  const { overview, dashboard } = data;
  const zoneWorkItems = sortedWorkItems.filter((workItem) => workItem.zoneId === controls.zoneId);

  function handleSelectZone(zoneId: string | null) {
    controls.setZoneId(zoneId);
    setSelectedWorkItemId(null);
  }

  function handleSelectWorkItem(workItemId: string) {
    const workItem = overview.workItems.find((candidate) => candidate.id === workItemId);

    if (!workItem)
      return;

    controls.setZoneId(workItem.zoneId);
    setSelectedWorkItemId(workItemId);
    controls.setView("plan");
  }

  return (
    <>
      {!controls.isSidebarHidden && (
        <SecondarySidebarPortal>
          <PlanSidebar
            tree={tree}
            selectedZoneId={controls.zoneId}
            onSelectZone={handleSelectZone}
            onCollapse={() => controls.setIsSidebarHidden(true)}
          />
        </SecondarySidebarPortal>
      )}

      <div className="flex min-h-0 min-w-0 flex-1 flex-col gap-4 px-4 pt-4 md:px-6">
        <PlanToolbar
          zones={overview.zones}
          query={controls.query}
          zoneId={controls.zoneId}
          status={controls.status}
          sort={controls.sort}
          view={controls.view}
          isSidebarHidden={controls.isSidebarHidden}
          onQueryChange={controls.setQuery}
          onZoneChange={handleSelectZone}
          onStatusChange={controls.setStatus}
          onSortChange={controls.setSort}
          onViewChange={controls.setView}
          onShowSidebar={() => controls.setIsSidebarHidden(false)}
        />

        {controls.view === "kanban"
          ? (
              <KanbanBoard
                workItems={sortedWorkItems}
                statuses={dashboard.statuses}
                zones={overview.zones}
                latestEvidences={latestEvidences}
                visibleStatus={controls.status}
                simulatedToday={overview.project.simulatedToday}
                onOpen={handleSelectWorkItem}
              />
            )
          : (
              <PlanMapView
                overview={overview}
                statuses={dashboard.statuses}
                latestEvidences={latestEvidences}
                zoneWorkItems={zoneWorkItems}
                visibleWorkItemIds={visibleWorkItemIds}
                selectedZoneId={controls.zoneId}
                selectedWorkItemId={selectedWorkItemId}
                onSelectZone={handleSelectZone}
                onSelectWorkItem={handleSelectWorkItem}
              />
            )}
      </div>
    </>
  );
}
