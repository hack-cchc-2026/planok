"use client";

import { Map, Upload } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { SecondarySidebarPortal } from "@/shared/lib/layout";
import { useProjectSelectionContext } from "@/shared/lib/project-selection";
import { filterWorkItems, sortWorkItems } from "@/shared/lib/work-item-filters";
import { Button, EmptyState, ErrorState, Modal, PageSkeleton } from "@/shared/ui";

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
import { SheetFormModal, SheetPlanView } from "./sheet-plan";
import { WorkItemDetailModal, type ZoneOption } from "./work-item-detail";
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
  const dataSource = useDataSource();
  const [isSheetFormOpen, setIsSheetFormOpen] = useState(false);
  const [createdSheetId, setCreatedSheetId] = useState<string | null>(null);
  const canEditPlan = Boolean(projectSelection?.canCreateProject)
    && projectSelection?.selectedProject?.status !== "archivado";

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

  // Al recargar tras un cambio se mantiene la pantalla (lámina, piso y capas elegidas) en vez del esqueleto.
  if (isLoading && !data)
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

  const sheets = data?.sheets ?? [];
  const hasSheets = sheets.length > 0;
  const hasWorkItemsWithoutPlan = Boolean(
    data && !hasSheets && data.overview.zones.length === 0 && data.overview.workItems.length > 0,
  );

  const addSheetButton = canEditPlan
    ? (
        <Button variant="secondary" size="sm" onClick={() => setIsSheetFormOpen(true)}>
          <Upload className="h-4 w-4" aria-hidden />
          Agregar lámina
        </Button>
      )
    : null;

  const sheetFormModal = (
    <SheetFormModal
      mode={isSheetFormOpen ? { kind: "sheet" } : null}
      onClose={() => setIsSheetFormOpen(false)}
      onSaved={(sheetId) => {
        setIsSheetFormOpen(false);
        setCreatedSheetId(sheetId);
        setView("plan");
      }}
    />
  );

  if (!data || !tree || (data.overview.zones.length === 0 && !hasWorkItemsWithoutPlan && !hasSheets)) {
    return (
      <>
        {!controls.isSidebarHidden && projectNodes.length > 0 && (
          <SecondarySidebarPortal>{renderSidebar(false)}</SecondarySidebarPortal>
        )}
        <EmptyState
          icon={Map}
          title="Todavía no hay recintos"
          message={canEditPlan
            ? "Este proyecto aún no tiene plano ni partidas. Sube una lámina (DXF, PDF o imagen) para dibujar sus recintos."
            : "Este proyecto aún no tiene plano ni partidas. Cuando se carguen, el plano aparecerá aquí."}
          action={addSheetButton}
        />
        {sheetFormModal}
      </>
    );
  }

  const { overview, dashboard } = data;
  const selectedWorkItem = overview.workItems.find((workItem) => workItem.id === selectedWorkItemId) ?? null;

  const zoneOptions: ZoneOption[] | undefined = canEditPlan && hasSheets
    ? sheets.flatMap((sheet) => sheet.zones.map((zone) => ({
        id: zone.id,
        label: `${sheet.code ?? sheet.name} · ${zone.name}`,
      })))
    : undefined;

  async function handleChangeZone(zoneId: string | null) {
    if (selectedWorkItem)
      await dataSource.assignWorkItemZone(selectedWorkItem.id, zoneId);
  }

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
              <>
                {addSheetButton && (
                  <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-dashed border-line/20 p-3">
                    <p className="text-sm text-content-muted">
                      Las partidas aún no tienen plano. Sube la planta de arquitectura para ubicarlas por recinto y piso.
                    </p>
                    {addSheetButton}
                  </div>
                )}
                <WorkItemTable
                  workItems={sortedWorkItems}
                  statuses={dashboard.statuses}
                  statusNotes={dashboard.statusNotes}
                  onOpen={setSelectedWorkItemId}
                />
              </>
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
                  : hasSheets
                    ? (
                        <SheetPlanView
                          sheets={sheets}
                          workItems={overview.workItems}
                          statuses={dashboard.statuses}
                          statusNotes={dashboard.statusNotes}
                          visibleWorkItemIds={visibleWorkItemIds}
                          selectedZoneId={controls.zoneId}
                          canEdit={canEditPlan}
                          initialEditingSheetId={createdSheetId}
                          onSelectZone={controls.setZoneId}
                          onOpenWorkItem={setSelectedWorkItemId}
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
        zoneOptions={zoneOptions}
        onChangeZone={zoneOptions ? handleChangeZone : undefined}
        onClose={() => setSelectedWorkItemId(null)}
      />
      {sheetFormModal}
    </>
  );
}
