"use client";

import { Layers, Minus, Pencil, PencilRuler, Plus, Trash2, Upload, X } from "lucide-react";
import { useMemo, useState } from "react";

import { ProposeCriteriaButton } from "@/modules/criteria/components";
import { useDataSource } from "@/shared/lib/data-source";
import { cn } from "@/shared/lib/utils";
import { formatLevel } from "@/shared/lib/work-item-filters";
import { Button, Modal, StatusChip } from "@/shared/ui";
import type { PlanSheet, SheetLayer, WorkItem, WorkItemStatus, WorkItemStatusNote } from "@/types";

import { describeLevels, listFloorWorkItems, pickInitialLevel, summarizeZonesOnFloor } from "../../lib/sheets";
import { LAYER_DISCIPLINE_COLORS } from "./layer-colors";
import { SheetCanvas } from "./SheetCanvas";
import { SheetFormModal, type SheetFormMode } from "./SheetFormModal";
import { SheetZoneButton } from "./SheetZoneButton";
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
    <div className="flex min-h-0 flex-1 flex-col gap-3 pb-4">
      <div className="flex flex-wrap items-center gap-2">
        <div role="tablist" aria-label="Láminas" className="flex flex-wrap gap-1 rounded-xl bg-canvas p-1">
          {sheets.map((item) => (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={item.id === sheet.id}
              onClick={() => {
                setSelectedSheetId(item.id);
                setEditingSheetId(null);
                onSelectZone(null);
              }}
              className={cn(
                "rounded-lg px-3 py-1.5 text-sm font-semibold transition-colors",
                item.id === sheet.id ? "bg-surface text-content-strong shadow-sm" : "text-content-muted hover:text-content-strong",
              )}
            >
              {item.code ? `${item.code} · ${item.name}` : item.name}
            </button>
          ))}
        </div>

        {canEdit && !isEditing && (
          <div className="ml-auto flex flex-wrap gap-2">
            <Button variant="secondary" size="sm" onClick={() => setFormMode({ kind: "sheet" })}>
              <Upload className="h-4 w-4" aria-hidden />
              Agregar lámina
            </Button>
            <Button variant="secondary" size="sm" onClick={() => setFormMode({ kind: "layer", sheet })}>
              <Layers className="h-4 w-4" aria-hidden />
              Agregar capa
            </Button>
            {sheet.layers.length > 0 && <ProposeCriteriaButton sheetId={sheet.id} />}
            <Button variant="secondary" size="sm" onClick={() => setEditingSheetId(sheet.id)}>
              <PencilRuler className="h-4 w-4" aria-hidden />
              Editar recintos
            </Button>
            <Button variant="ghost" size="sm" aria-label="Editar nombre y pisos" onClick={() => setFormMode({ kind: "edit", sheet })}>
              <Pencil className="h-4 w-4" aria-hidden />
            </Button>
            <Button variant="ghost" size="sm" aria-label="Borrar lámina" onClick={() => setPendingDelete({ kind: "sheet", sheet })}>
              <Trash2 className="h-4 w-4" aria-hidden />
            </Button>
          </div>
        )}
      </div>

      <div className="flex flex-wrap items-center gap-3">
        <label className="flex items-center gap-2 text-sm font-semibold text-content-strong">
          Piso
          <select
            value={level ?? ""}
            disabled={sheet.levels.length === 0}
            onChange={(event) => setLevelBySheet((current) => ({ ...current, [sheet.id]: Number(event.target.value) }))}
            className="h-9 rounded-lg border border-line/15 bg-surface px-2 text-sm"
          >
            {sheet.levels.length === 0 && <option value="">Sin pisos</option>}
            {sheet.levels.map((option) => (
              <option key={option} value={option}>{formatLevel(option)}</option>
            ))}
          </select>
        </label>
        <span className="text-sm text-content-muted">{describeLevels(sheet.levels)}</span>

        {sheet.layers.length > 0 && (
          <div className="flex flex-wrap items-center gap-1.5" aria-label="Capas de especialidad">
            {sheet.layers.map((layer) => (
              <span key={layer.id} className="flex items-center">
                <button
                  type="button"
                  aria-pressed={visibleLayerIds.has(layer.id)}
                  onClick={() => toggleLayer(layer.id)}
                  className={cn(
                    "flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold transition-colors",
                    visibleLayerIds.has(layer.id) ? "text-white" : "bg-surface text-content",
                  )}
                  style={{
                    borderColor: LAYER_DISCIPLINE_COLORS[layer.discipline],
                    backgroundColor: visibleLayerIds.has(layer.id) ? LAYER_DISCIPLINE_COLORS[layer.discipline] : undefined,
                  }}
                >
                  <span
                    className="h-2 w-2 rounded-full"
                    style={{ backgroundColor: visibleLayerIds.has(layer.id) ? "white" : LAYER_DISCIPLINE_COLORS[layer.discipline] }}
                    aria-hidden
                  />
                  {layer.name}
                </button>
                {canEdit && !isEditing && (
                  <button
                    type="button"
                    aria-label={`Borrar capa ${layer.name}`}
                    onClick={() => setPendingDelete({ kind: "layer", sheet, layer })}
                    className="rounded-full p-1 text-content-muted hover:text-red-700"
                  >
                    <X className="h-3.5 w-3.5" aria-hidden />
                  </button>
                )}
              </span>
            ))}
          </div>
        )}

        <div className="ml-auto flex items-center gap-1" aria-label="Zoom">
          <Button
            variant="ghost"
            size="sm"
            aria-label="Alejar"
            disabled={zoom === ZOOM_STEPS[0]}
            onClick={() => setZoom(ZOOM_STEPS[Math.max(0, ZOOM_STEPS.indexOf(zoom) - 1)] ?? 1)}
          >
            <Minus className="h-4 w-4" aria-hidden />
          </Button>
          <span className="tabular w-12 text-center text-sm text-content-muted">{`${Math.round(zoom * 100)}%`}</span>
          <Button
            variant="ghost"
            size="sm"
            aria-label="Acercar"
            disabled={zoom === ZOOM_STEPS[ZOOM_STEPS.length - 1]}
            onClick={() => setZoom(ZOOM_STEPS[Math.min(ZOOM_STEPS.length - 1, ZOOM_STEPS.indexOf(zoom) + 1)] ?? 1)}
          >
            <Plus className="h-4 w-4" aria-hidden />
          </Button>
        </div>
      </div>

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
            <div className="grid min-h-0 flex-1 gap-4 2xl:grid-cols-[minmax(0,1fr)_20rem]">
              <SheetCanvas sheet={sheet} visibleLayerIds={visibleLayerIds} zoom={zoom}>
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

              <aside className="flex min-h-0 flex-col gap-3 rounded-2xl border border-line/10 bg-surface p-4">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex flex-col">
                    <h3 className="text-base font-semibold text-content-strong">
                      {level === null ? "Partidas de la lámina" : `Partidas del ${formatLevel(level).toLowerCase()}`}
                    </h3>
                    <p className="text-sm text-content-muted">
                      {selectedZone
                        ? `En ${selectedZone.name}`
                        : `${floorWorkItems.length} partidas · ${doneCount} cumplidas · ${lateCount} atrasadas`}
                    </p>
                  </div>
                  {selectedZone && (
                    <Button variant="ghost" size="sm" onClick={() => onSelectZone(null)}>Ver todas</Button>
                  )}
                </div>

                {sheet.zones.length === 0 && listedWorkItems.length === 0
                  ? (
                      <p className="rounded-xl border border-dashed border-line/20 p-4 text-sm text-content-muted">
                        {canEdit
                          ? sheet.proposedZones.length > 0
                            ? `Esta lámina aún no tiene recintos. En «Editar recintos» puedes usar los ${sheet.proposedZones.length} que se leyeron del DXF.`
                            : "Esta lámina aún no tiene recintos. Usa «Editar recintos» para dibujarlos."
                          : "Esta lámina aún no tiene recintos."}
                      </p>
                    )
                  : listedWorkItems.length === 0
                    ? (
                        <p className="rounded-xl border border-dashed border-line/20 p-4 text-sm text-content-muted">
                          {selectedZone
                            ? "No hay partidas en este recinto. Desde el detalle de una partida puedes elegir su recinto."
                            : "No hay partidas en este piso."}
                        </p>
                      )
                    : (
                        <ul className="flex min-h-0 flex-1 flex-col gap-2 overflow-y-auto">
                          {listedWorkItems.map((workItem) => (
                            <li key={workItem.id}>
                              <button
                                type="button"
                                onClick={() => onOpenWorkItem(workItem.id)}
                                className="flex w-full flex-col gap-1.5 rounded-xl border border-line/10 p-3 text-left hover:border-line/25 hover:bg-hover/[0.04]"
                              >
                                <span className="text-sm font-semibold text-content-strong">{workItem.name}</span>
                                <span className="flex flex-wrap items-center gap-2 text-xs text-content-muted">
                                  {`${workItem.edtCode ?? workItem.id} · ${workItem.zoneId ? zoneNames[workItem.zoneId] ?? "Recinto" : "Todo el piso"}`}
                                  <StatusChip status={statuses[workItem.id] ?? "pendiente"} notes={statusNotes[workItem.id]} />
                                </span>
                              </button>
                            </li>
                          ))}
                        </ul>
                      )}
              </aside>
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
