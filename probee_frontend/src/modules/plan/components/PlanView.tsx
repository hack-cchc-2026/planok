"use client";

import { Map } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import { SecondarySidebarPortal } from "@/shared/lib/layout";
import { useProjectSelectionContext } from "@/shared/lib/project-selection";
import { filterWorkItems, sortWorkItems } from "@/shared/lib/work-item-filters";
import { EmptyState, ErrorState, Modal, PageSkeleton } from "@/shared/ui";

import { usePlanControls, usePlanData } from "../hooks";
import {
  buildPlanTree,
  buildProjectForest,
  findLatestEvidences,
} from "../lib";
import { KanbanBoard } from "./kanban/KanbanBoard";
import { PlanMapView } from "./PlanMapView";
import { PlanSidebar } from "./plan-sidebar/PlanSidebar";
import { PlanToolbar } from "./plan-toolbar/PlanToolbar";
import { WorkItemDetailModal } from "./work-item-detail";
import { WorkItemTable } from "./work-item-table";

export function PlanView() {
  const { data, error, errorStatus, isLoading, reload } = usePlanData();
  const controls = usePlanControls();
  const [selectedWorkItemId, setSelectedWorkItemId] = useState<string | null>(null);
  const [isTreeOpen, setIsTreeOpen] = useState(false);
  const requestedWorkItemId = useSearchParams().get("workItem");
  const { setView, setZoneId } = controls;
  const projectSelection = useProjectSelectionContext();
  const selectedProjectId = projectSelection?.selectedProject?.id ?? null;
  const previousProjectIdRef = useRef(selectedProjectId);

  // Los recintos son de cada proyecto: al cambiar de proyecto se quita el filtro por recinto.
  useEffect(() => {
    if (previousProjectIdRef.current !== selectedProjectId)
      setZoneId(null);

    previousProjectIdRef.current = selectedProjectId;
  }, [selectedProjectId, setZoneId]);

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

  const projectNodes = useMemo(
    () => (projectSelection
      ? buildProjectForest(projectSelection.projects, selectedProjectId, tree)
      : tree ? [tree] : []),
    [projectSelection, selectedProjectId, tree],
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

  function renderSidebar(isEmbedded: boolean, onDone?: () => void) {
    return (
      <PlanSidebar
        isEmbedded={isEmbedded}
        nodes={projectNodes}
        selectedZoneId={controls.zoneId}
        onSelectZone={(zoneId) => {
          controls.setZoneId(zoneId);
          onDone?.();
        }}
        onSelectProject={projectSelection
          ? (projectId) => {
              projectSelection.selectProject(projectId);
              onDone?.();
            }
          : undefined}
        onCreateProject={projectSelection?.canCreateProject
          ? () => {
              onDone?.();
              projectSelection.openCreateProject();
            }
          : undefined}
        onCollapse={isEmbedded ? () => onDone?.() : () => controls.setIsSidebarHidden(true)}
      />
    );
  }

  const hasWorkItemsWithoutPlan = Boolean(data && data.overview.zones.length === 0 && data.overview.workItems.length > 0);

  if (!data || !tree || (data.overview.zones.length === 0 && !hasWorkItemsWithoutPlan)) {
    return (
      <>
        {!controls.isSidebarHidden && projectNodes.length > 0 && (
          <SecondarySidebarPortal>{renderSidebar(false)}</SecondarySidebarPortal>
        )}
        <EmptyState
          icon={Map}
          title="Todavía no hay recintos"
          message="Este proyecto aún no tiene plano ni partidas. Cuando se carguen, el plano aparecerá aquí."
        />
      </>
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
        <SecondarySidebarPortal>{renderSidebar(false)}</SecondarySidebarPortal>
      )}

      <div className="flex min-h-0 min-w-0 flex-1 flex-col gap-4 px-4 pt-4 md:px-6">
        {hasWorkItemsWithoutPlan
          ? (
              <WorkItemTable
                workItems={sortedWorkItems}
                statuses={dashboard.statuses}
                statusNotes={dashboard.statusNotes}
                onOpen={setSelectedWorkItemId}
              />
            )
          : (
              <>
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
                        today={overview.today}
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
              </>
            )}
      </div>

      <Modal isOpen={isTreeOpen} title="Proyectos y planos" onClose={() => setIsTreeOpen(false)}>
        {renderSidebar(true, () => setIsTreeOpen(false))}
      </Modal>
      <WorkItemDetailModal
        workItem={selectedWorkItem}
        status={selectedWorkItem ? dashboard.statuses[selectedWorkItem.id] ?? "pendiente" : "pendiente"}
        statusNotes={selectedWorkItem ? dashboard.statusNotes[selectedWorkItem.id] : undefined}
        zone={overview.zones.find((zone) => zone.id === selectedWorkItem?.zoneId)}
        evidences={data.evidences.filter((evidence) => evidence.workItemId === selectedWorkItemId)}
        geofence={overview.project.geofence}
        today={overview.today}
        onClose={() => setSelectedWorkItemId(null)}
      />
    </>
  );
}
