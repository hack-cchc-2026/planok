"use client";

import { Map } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { SecondarySidebarPortal } from "@/shared/lib/layout";
import { filterWorkItems, sortWorkItems } from "@/shared/lib/work-item-filters";
import { EmptyState, ErrorState, Modal, PageSkeleton } from "@/shared/ui";

import { usePlanControls, usePlanData } from "../hooks";
import {
  buildPlanTree,
  findLatestEvidences,
} from "../lib";
import { KanbanBoard } from "./kanban/KanbanBoard";
import { PlanMapView } from "./PlanMapView";
import { PlanSidebar } from "./plan-sidebar/PlanSidebar";
import { PlanToolbar } from "./plan-toolbar/PlanToolbar";
import { WorkItemDetailModal } from "./work-item-detail";

export function PlanView() {
  const { data, error, errorStatus, isLoading, reload } = usePlanData();
  const controls = usePlanControls();
  const [selectedWorkItemId, setSelectedWorkItemId] = useState<string | null>(null);
  const [isTreeOpen, setIsTreeOpen] = useState(false);
  const requestedWorkItemId = useSearchParams().get("workItem");
  const { setView } = controls;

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

    setSelectedWorkItemId(requestedWorkItem.id);
    setView("plan");
  }, [data, requestedWorkItemId, setView]);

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

  if (error && errorStatus !== 404)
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
  const selectedWorkItem = overview.workItems.find((workItem) => workItem.id === selectedWorkItemId) ?? null;

  function handleMapZoneClick(zoneId: string) {
    controls.setZoneId(controls.zoneId === zoneId ? null : zoneId);
  }

  return (
    <>
      {!controls.isSidebarHidden && (
        <SecondarySidebarPortal>
          <PlanSidebar
            tree={tree}
            selectedZoneId={controls.zoneId}
            onSelectZone={controls.setZoneId}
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
          onZoneChange={controls.setZoneId}
          onStatusChange={controls.setStatus}
          onSortChange={controls.setSort}
          onViewChange={controls.setView}
          onShowSidebar={() => controls.setIsSidebarHidden(false)}
          onOpenTree={() => setIsTreeOpen(true)}
        />

        {controls.view === "kanban"
          ? (
              <KanbanBoard
                workItems={sortedWorkItems}
                statuses={dashboard.statuses}
                statusNotes={dashboard.statusNotes}
                zones={overview.zones}
                latestEvidences={latestEvidences}
                visibleStatus={controls.status}
                simulatedToday={overview.project.simulatedToday}
                onOpen={setSelectedWorkItemId}
              />
            )
          : (
              <PlanMapView
                overview={overview}
                statuses={dashboard.statuses}
                statusNotes={dashboard.statusNotes}
                visibleWorkItemIds={visibleWorkItemIds}
                selectedZoneId={controls.zoneId}
                selectedWorkItemId={selectedWorkItemId}
                onSelectZone={handleMapZoneClick}
                onSelectWorkItem={setSelectedWorkItemId}
              />
            )}
      </div>

      <Modal isOpen={isTreeOpen} title="Planos" onClose={() => setIsTreeOpen(false)}>
        <PlanSidebar
          isEmbedded
          tree={tree}
          selectedZoneId={controls.zoneId}
          onSelectZone={(zoneId) => {
            controls.setZoneId(zoneId);
            setIsTreeOpen(false);
          }}
          onCollapse={() => setIsTreeOpen(false)}
        />
      </Modal>
      <WorkItemDetailModal
        workItem={selectedWorkItem}
        status={selectedWorkItem ? dashboard.statuses[selectedWorkItem.id] ?? "pendiente" : "pendiente"}
        statusNotes={selectedWorkItem ? dashboard.statusNotes[selectedWorkItem.id] : undefined}
        zone={overview.zones.find((zone) => zone.id === selectedWorkItem?.zoneId)}
        evidences={data.evidences.filter((evidence) => evidence.workItemId === selectedWorkItemId)}
        geofence={overview.project.geofence}
        simulatedToday={overview.project.simulatedToday}
        onClose={() => setSelectedWorkItemId(null)}
      />
    </>
  );
}
