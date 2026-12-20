"use client";

import { Layers, Minus, Pencil, PencilRuler, Plus, ScanSearch, Trash2, Upload, X } from "lucide-react";
import { useMemo, useState } from "react";

import { ProposeCriteriaButton } from "@/modules/criteria/components";
import { useDataSource } from "@/shared/lib/data-source";
import { cn } from "@/shared/lib/utils";
import { formatLevel } from "@/shared/lib/work-item-filters";
import { ActionMenu, Button, Card, Modal } from "@/shared/ui";
import { ChevronUpDownIcon } from "@/shared/ui/icons";
import type { PlanSheet, SheetLayer, WorkItem, WorkItemStatus, WorkItemStatusNote } from "@/types";

import type { PlanDimension } from "../../lib";

import { describeLevels, listFloorWorkItems, pickInitialLevel, summarizeZonesOnFloor } from "../../lib/sheets";
import { LAYER_DISCIPLINE_COLORS } from "./layer-colors";
import { PlanDimensionToggle } from "../plan-toolbar/PlanDimensionToggle";
import { ProposedZoneOverlay } from "./ProposedZoneOverlay";
import { SheetCanvas } from "./SheetCanvas";
import type { SheetZone3D } from "./SheetPlan3D";
import { SheetPlan3DLoader } from "./SheetPlan3DLoader";
import { SheetFormModal, type SheetFormMode } from "./SheetFormModal";
import { SheetZoneButton } from "./SheetZoneButton";
import { SheetWorkItemsPanel } from "./SheetWorkItemsPanel";
import { SheetZoneEditor } from "./SheetZoneEditor";

const ZOOM_STEPS = [1, 1.5, 2, 3];

interface SheetPlanViewProps {
  sheets: PlanSheet[];
  workItems: WorkItem[];
  statuses: Record<string, WorkItemStatus>;
  statusNotes: Record<string, WorkItemStatusNote[]>;
  /** Partidas que dejan ver la búsqueda y el estado; null si no hay filtros. */
  visibleWorkItemIds: ReadonlySet<string> | null;
  selectedZoneId: string | null;
  canEdit: boolean;
  /** Lámina recién subida: se abre en modo de edición de recintos. */
  initialEditingSheetId?: string | null;
  onSelectZone: (zoneId: string | null) => void;
  onOpenWorkItem: (workItemId: string) => void;
}

type PendingDelete = { kind: "sheet"; sheet: PlanSheet } | { kind: "layer"; sheet: PlanSheet; layer: SheetLayer };

export function SheetPlanView({
  sheets,
  workItems,
  statuses,
  statusNotes,
  visibleWorkItemIds,
  selectedZoneId,
  canEdit,
  initialEditingSheetId = null,
  onSelectZone,
  onOpenWorkItem,
}: SheetPlanViewProps) {
  const dataSource = useDataSource();
  const [selectedSheetId, setSelectedSheetId] = useState<string | null>(initialEditingSheetId);
  const [lastSaved, setLastSaved] = useState<PlanSheet | null>(null);
  const [levelBySheet, setLevelBySheet] = useState<Record<string, number | null>>({});
  const [visibleLayerIds, setVisibleLayerIds] = useState<Set<string>>(new Set());
  const [zoom, setZoom] = useState(1);
  const [dimension, setDimension] = useState<PlanDimension>("flat");
  const [editingSheetId, setEditingSheetId] = useState<string | null>(initialEditingSheetId);
  const [formMode, setFormMode] = useState<SheetFormMode | null>(null);
  const [pendingDelete, setPendingDelete] = useState<PendingDelete | null>(null);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  // Recién guardada, la lámina puede no estar aún en la lista recargada.
  const sheet = sheets.find((item) => item.id === selectedSheetId)
    ?? (lastSaved?.id === selectedSheetId ? lastSaved : null)
    ?? sheets[0];

  const level = sheet
    ? (sheet.id in levelBySheet ? levelBySheet[sheet.id] ?? null : pickInitialLevel(sheet.levels, workItems, sheet.zones))
    : null;

  const floorWorkItems = useMemo(
    () => (sheet ? listFloorWorkItems(workItems, sheet.zones, level) : []),
    [sheet, workItems, level],
  );
  const summaries = useMemo(
    () => (sheet ? summarizeZonesOnFloor(sheet.zones, floorWorkItems, statuses) : {}),
    [sheet, floorWorkItems, statuses],
  );

  if (!sheet)
    return null;

  const selectedZone = sheet.zones.find((zone) => zone.id === selectedZoneId) ?? null;
  const lateCount = floorWorkItems.filter((workItem) => statuses[workItem.id] === "atrasada").length;
  const doneCount = floorWorkItems.filter((workItem) => statuses[workItem.id] === "cumplida").length;
  const zoneNames = Object.fromEntries(sheet.zones.map((zone) => [zone.id, zone.name]));
  const listedWorkItems = floorWorkItems.filter((workItem) =>
    (!selectedZone || workItem.zoneId === selectedZone.id)
    && (!visibleWorkItemIds || visibleWorkItemIds.has(workItem.id)));
  const isEditing = editingSheetId === sheet.id;
  const showsProposedZones = sheet.zones.length === 0 && sheet.proposedZones.length > 0;
  const zones3D: SheetZone3D[] = showsProposedZones
    ? sheet.proposedZones.map((zone, index) => ({
        id: `proposed-${index}`,
        name: zone.name,
        floorPlan: zone.floorPlan,
        tone: "gray",
        isInteractive: false,
      }))
    : sheet.zones.map((zone) => ({
        id: zone.id,
        name: zone.name,
        floorPlan: zone.floorPlan,
        tone: summaries[zone.id]?.tone ?? "gray",
        isInteractive: true,
      }));
  const noZonesMessage = canEdit
    ? sheet.proposedZones.length > 0
      ? `Esta lámina aún no tiene recintos. En «Editar recintos» puedes usar los ${sheet.proposedZones.length} que se leyeron del DXF.`
      : "Esta lámina aún no tiene recintos. Usa «Editar recintos» para dibujarlos."
    : "Esta lámina aún no tiene recintos.";
  const emptyMessage = sheet.zones.length === 0 && listedWorkItems.length === 0
    ? noZonesMessage
    : listedWorkItems.length === 0
      ? selectedZone
        ? "No hay partidas en este recinto. Desde el detalle de una partida puedes elegir su recinto."
        : "No hay partidas en este piso."
      : null;

  function toggleLayer(layerId: string) {
    setVisibleLayerIds((current) => {
      const next = new Set(current);
      if (next.has(layerId))
        next.delete(layerId);
      else
        next.add(layerId);
      return next;
    });
  }

  async function confirmDelete() {
    if (!pendingDelete)
      return;

    setIsDeleting(true);
    setDeleteError(null);

    try {
      if (pendingDelete.kind === "sheet") {
        await dataSource.deleteSheet(pendingDelete.sheet.id);
        setSelectedSheetId(sheets.find((item) => item.id !== pendingDelete.sheet.id)?.id ?? null);
      } else {
        await dataSource.deleteSheetLayer(pendingDelete.sheet.id, pendingDelete.layer.id);
      }
      setPendingDelete(null);
    } catch (caught) {
      setDeleteError(caught instanceof Error ? caught.message : "No se pudo borrar.");
    } finally {
      setIsDeleting(false);
    }
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-4 pb-4">
      <Card className="flex flex-col gap-4 p-3 sm:p-4">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
          <div role="tablist" aria-label="Láminas" className="flex min-w-0 gap-1 overflow-x-auto rounded-full bg-canvas p-1 ring-1 ring-inset ring-line/[0.08]">
            {sheets.map((item) => {
              const isActive = item.id === sheet.id;

              return (
                <button
                  key={item.id}
                  type="button"
                  role="tab"
                  aria-selected={isActive}
                  onClick={() => {
                    setSelectedSheetId(item.id);
                    setEditingSheetId(null);
                    onSelectZone(null);
                  }}
                  className={cn(
                    "flex min-h-9 shrink-0 items-center gap-2 whitespace-nowrap rounded-full px-3.5 text-sm font-medium outline-none transition-colors focus-visible:outline-2 focus-visible:outline-accent",
                    isActive ? "bg-surface text-content-strong shadow-sm ring-1 ring-line/10" : "text-content-muted hover:text-content-strong",
                  )}
                >
                  {item.code && (
                    <span className={cn("tabular rounded-md px-1.5 py-0.5 text-sm font-semibold", isActive ? "bg-brand-50 text-brand-700" : "bg-surface/70 text-content-muted")}>
                      {item.code}
                    </span>
                  )}
                  {item.name}
                </button>
              );
            })}
          </div>
          {canEdit && !isEditing && (
            <div className="flex flex-wrap items-center gap-2 lg:shrink-0">
              {sheet.layers.length > 0 && <ProposeCriteriaButton sheetId={sheet.id} />}
              <Button size="sm" onClick={() => setEditingSheetId(sheet.id)}>
                <PencilRuler className="h-4 w-4" aria-hidden />
                Editar recintos
              </Button>
              <ActionMenu
                label="Más acciones de la lámina"
                items={[
                  { key: "add-sheet", label: "Agregar lámina", icon: Upload, onSelect: () => setFormMode({ kind: "sheet" }) },
                  { key: "add-layer", label: "Agregar capa", icon: Layers, onSelect: () => setFormMode({ kind: "layer", sheet }) },
                  { key: "edit", label: "Editar nombre y pisos", icon: Pencil, onSelect: () => setFormMode({ kind: "edit", sheet }) },
                  { key: "delete", label: "Borrar lámina", icon: Trash2, tone: "danger", onSelect: () => setPendingDelete({ kind: "sheet", sheet }) },
                ]}
              />
            </div>
          )}
        </div>
        <div className="flex flex-wrap items-center gap-3 border-t border-line/[0.07] pt-4">
          <div className="flex items-center gap-3">
            <div className="relative">
              <label htmlFor={`sheet-level-${sheet.id}`} className="sr-only">Piso</label>
              <select
                id={`sheet-level-${sheet.id}`}
                value={level ?? ""}
                disabled={sheet.levels.length === 0}
                onChange={(event) => setLevelBySheet((current) => ({ ...current, [sheet.id]: Number(event.target.value) }))}
                className="h-11 min-w-[9rem] appearance-none rounded-full border border-line/15 bg-elevated pl-4 pr-10 text-base font-medium text-content-strong shadow-sm outline-none transition-colors hover:border-line/25 focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 disabled:opacity-60 md:text-sm"
              >
                {sheet.levels.length === 0 && <option value="">Sin pisos</option>}
                {sheet.levels.map((option) => (
                  <option key={option} value={option}>{formatLevel(option)}</option>
                ))}
              </select>
              <ChevronUpDownIcon className="pointer-events-none absolute right-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-content-faint" />
            </div>
            <span className="hidden text-sm text-content-muted sm:inline">{describeLevels(sheet.levels)}</span>
          </div>
          {sheet.layers.length > 0 && (
            <div className="order-last flex w-full flex-wrap items-center gap-2 md:order-none md:w-auto md:border-l md:border-line/10 md:pl-3" aria-label="Capas de especialidad">
              <span className="text-sm font-medium text-content-muted">Capas</span>
              {sheet.layers.map((layer) => {
                const isVisible = visibleLayerIds.has(layer.id);
                const color = LAYER_DISCIPLINE_COLORS[layer.discipline];

                return (
                  <span
                    key={layer.id}
                    className={cn(
                      "flex items-center rounded-full ring-1 ring-inset transition-colors",
                      isVisible ? "ring-transparent" : "bg-surface ring-line/15",
                    )}
                    style={isVisible ? { backgroundColor: `${color}1f`, boxShadow: `inset 0 0 0 1px ${color}66` } : undefined}
                  >
                    <button
                      type="button"
                      aria-pressed={isVisible}
                      onClick={() => toggleLayer(layer.id)}
                      className="flex min-h-9 items-center gap-2 rounded-full pl-3 pr-3 text-sm font-medium text-content-strong outline-none focus-visible:outline-2 focus-visible:outline-accent"
                    >
                      <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: color, opacity: isVisible ? 1 : 0.55 }} aria-hidden />
                      {layer.name}
                    </button>
                    {canEdit && !isEditing && (
                      <button
                        type="button"
                        aria-label={`Borrar capa ${layer.name}`}
                        onClick={() => setPendingDelete({ kind: "layer", sheet, layer })}
                        className="-ml-1.5 mr-1 flex h-7 w-7 items-center justify-center rounded-full text-content-faint outline-none hover:bg-red-50 hover:text-red-700 focus-visible:outline-2 focus-visible:outline-accent"
                      >
                        <X className="h-3.5 w-3.5" aria-hidden />
                      </button>
                    )}
                  </span>
                );
              })}
            </div>
          )}
          <div className="ml-auto flex items-center gap-2">
            {!isEditing && <PlanDimensionToggle dimension={dimension} onChange={setDimension} />}
            {(isEditing || dimension === "flat") && (
              <div className="flex items-center rounded-full border border-line/15 bg-elevated p-0.5 shadow-sm" aria-label="Zoom">
                <button
                  type="button"
                  aria-label="Alejar"
                  disabled={zoom === ZOOM_STEPS[0]}
                  onClick={() => setZoom(ZOOM_STEPS[Math.max(0, ZOOM_STEPS.indexOf(zoom) - 1)] ?? 1)}
                  className="flex h-10 w-10 items-center justify-center rounded-full text-content-muted outline-none hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent disabled:opacity-40"
                >
                  <Minus className="h-4 w-4" aria-hidden />
                </button>
                <span className="tabular w-14 text-center text-sm font-medium text-content-strong">{`${Math.round(zoom * 100)} %`}</span>
                <button
                  type="button"
                  aria-label="Acercar"
                  disabled={zoom === ZOOM_STEPS[ZOOM_STEPS.length - 1]}
                  onClick={() => setZoom(ZOOM_STEPS[Math.min(ZOOM_STEPS.length - 1, ZOOM_STEPS.indexOf(zoom) + 1)] ?? 1)}
                  className="flex h-10 w-10 items-center justify-center rounded-full text-content-muted outline-none hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent disabled:opacity-40"
                >
                  <Plus className="h-4 w-4" aria-hidden />
                </button>
              </div>
            )}
          </div>
        </div>
      </Card>
      {showsProposedZones && !isEditing && (
        <div role="status" className="flex flex-col gap-3 rounded-2xl bg-brand-50/70 px-4 py-3 ring-1 ring-inset ring-brand-600/15 sm:flex-row sm:items-center sm:justify-between">
          <p className="flex items-start gap-2.5 text-base text-content md:text-sm">
            <ScanSearch className="mt-0.5 h-4 w-4 shrink-0 text-brand-700" aria-hidden />
            {canEdit
              ? `Se detectaron ${sheet.proposedZones.length} recintos en el plano. Confírmalos para asignarles partidas y ver su avance.`
              : `Se detectaron ${sheet.proposedZones.length} recintos en el plano. Quien edita el plan debe confirmarlos para ver su avance.`}
          </p>
          {canEdit && (
            <Button size="sm" className="shrink-0" onClick={() => setEditingSheetId(sheet.id)}>
              Confirmar recintos
            </Button>
          )}
        </div>
      )}
      {isEditing
        ? (
            <SheetZoneEditor
              key={sheet.id}
              sheet={sheet}
              visibleLayerIds={visibleLayerIds}
              zoom={zoom}
              onDone={() => setEditingSheetId(null)}
            />
          )
        : (
            <div className="grid min-h-0 flex-1 gap-4 xl:grid-cols-[minmax(0,1fr)_22rem]">
              {dimension === "3d"
                ? (
                    <SheetPlan3DLoader
                      sheet={sheet}
                      zones={zones3D}
                      selectedZoneId={selectedZoneId}
                      onSelectZone={(zoneId) => onSelectZone(zoneId === selectedZoneId ? null : zoneId)}
                    />
                  )
                : (
                    <SheetCanvas sheet={sheet} visibleLayerIds={visibleLayerIds} zoom={zoom}>
                      {showsProposedZones && sheet.proposedZones.map((zone) => <ProposedZoneOverlay key={zone.name} zone={zone} />)}
                      {sheet.zones.map((zone) => (
                        <SheetZoneButton
                          key={zone.id}
                          zone={zone}
                          summary={summaries[zone.id] ?? { tone: "gray", itemCount: 0, completedCount: 0 }}
                          isSelected={zone.id === selectedZoneId}
                          onSelect={(zoneId) => onSelectZone(zoneId === selectedZoneId ? null : zoneId)}
                        />
                      ))}
                    </SheetCanvas>
                  )}
              <SheetWorkItemsPanel
                level={level}
                floorCount={floorWorkItems.length}
                doneCount={doneCount}
                lateCount={lateCount}
                selectedZone={selectedZone}
                emptyMessage={emptyMessage}
                workItems={listedWorkItems}
                zoneNames={zoneNames}
                statuses={statuses}
                statusNotes={statusNotes}
                onClearZone={() => onSelectZone(null)}
                onOpenWorkItem={onOpenWorkItem}
              />
            </div>
          )}
      <SheetFormModal
        mode={formMode}
        onClose={() => setFormMode(null)}
        onSaved={(sheetId, created) => {
          const kind = formMode?.kind;
          setFormMode(null);
          setSelectedSheetId(sheetId);
          if (created) {
            setLastSaved(created);
            onSelectZone(null);
            if (canEdit)
              setEditingSheetId(created.id);
          }
          if (kind === "edit")
            setLevelBySheet((current) => {
              const next = { ...current };
              delete next[sheetId];
              return next;
            });
        }}
      />

      <Modal
        isOpen={pendingDelete !== null}
        title={pendingDelete?.kind === "layer" ? "Borrar capa" : "Borrar lámina"}
        onClose={() => {
          setPendingDelete(null);
          setDeleteError(null);
        }}
        footer={(
          <div className="flex items-center justify-end gap-3">
            <Button variant="secondary" disabled={isDeleting} onClick={() => setPendingDelete(null)}>Cancelar</Button>
            <Button disabled={isDeleting} onClick={confirmDelete} className="bg-red-600 hover:bg-red-700">Borrar</Button>
          </div>
        )}
      >
        <div className="flex flex-col gap-3 text-sm text-content">
          <p>
            {pendingDelete?.kind === "layer"
              ? `Se quita la capa ${pendingDelete.layer.name} de la lámina. El archivo original queda en los documentos del proyecto.`
              : `Se borra la lámina ${pendingDelete?.sheet.name ?? ""} con sus capas y recintos. Si alguna partida está en uno de sus recintos, primero cámbiala de recinto.`}
          </p>
          {deleteError && <p role="alert" className="font-semibold text-red-700">{deleteError}</p>}
        </div>
      </Modal>
    </div>
  );
}
