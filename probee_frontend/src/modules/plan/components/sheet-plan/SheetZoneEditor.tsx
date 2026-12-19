"use client";

import { Loader2, Sparkles, Trash2 } from "lucide-react";
import { useRef, useState, type PointerEvent } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { cn } from "@/shared/lib/utils";
import { Button } from "@/shared/ui";
import type { FloorPlan, PlanSheet, SheetZoneInput } from "@/types";

import { nextZoneName, rectFromCorners, toPercentPoint, type PercentPoint } from "../../lib/sheets";
import { INPUT_CLASS } from "./layer-colors";
import { SheetCanvas } from "./SheetCanvas";

interface DraftZone extends SheetZoneInput {
  key: string;
}

interface SheetZoneEditorProps {
  sheet: PlanSheet;
  visibleLayerIds: ReadonlySet<string>;
  zoom: number;
  onDone: () => void;
}

const EDIT_COLOR = "#2563eb";

let draftKey = 0;

function toDraft(zone: SheetZoneInput): DraftZone {
  draftKey += 1;
  return { ...zone, key: `draft-${draftKey}` };
}

/** Dibuja los recintos de una lámina arrastrando sobre ella; se guardan todos juntos. */
export function SheetZoneEditor({ sheet, visibleLayerIds, zoom, onDone }: SheetZoneEditorProps) {
  const dataSource = useDataSource();
  const [zones, setZones] = useState<DraftZone[]>(() =>
    sheet.zones.map((zone) => toDraft({ id: zone.id, name: zone.name, floorPlan: zone.floorPlan })),
  );
  const [selectedKey, setSelectedKey] = useState<string | null>(null);
  const [dragStart, setDragStart] = useState<PercentPoint | null>(null);
  const [dragRect, setDragRect] = useState<FloorPlan | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const surfaceRef = useRef<HTMLDivElement>(null);

  const names = new Set(zones.map((zone) => zone.name));
  const pendingProposals = sheet.proposedZones.filter((proposal) => !names.has(proposal.name));

  function pointFrom(event: PointerEvent<HTMLDivElement>): PercentPoint | null {
    const box = surfaceRef.current?.getBoundingClientRect();
    return box ? toPercentPoint(event.clientX, event.clientY, box) : null;
  }

  function handlePointerDown(event: PointerEvent<HTMLDivElement>) {
    if (event.target !== surfaceRef.current || isSaving)
      return;

    const point = pointFrom(event);
    if (!point)
      return;

    event.currentTarget.setPointerCapture?.(event.pointerId);
    setDragStart(point);
    setDragRect(null);
    setSelectedKey(null);
  }

  function handlePointerMove(event: PointerEvent<HTMLDivElement>) {
    const point = dragStart && pointFrom(event);
    if (dragStart && point)
      setDragRect(rectFromCorners(dragStart, point));
  }

  function handlePointerUp() {
    if (dragRect) {
      const zone = toDraft({ name: nextZoneName(zones.map((item) => item.name)), floorPlan: dragRect });
      setZones((current) => [...current, zone]);
      setSelectedKey(zone.key);
    }

    setDragStart(null);
    setDragRect(null);
  }

  function renameZone(key: string, name: string) {
    setZones((current) => current.map((zone) => (zone.key === key ? { ...zone, name } : zone)));
  }

  function removeZone(key: string) {
    setZones((current) => current.filter((zone) => zone.key !== key));
    setSelectedKey(null);
  }

  async function handleSave() {
    const blank = zones.find((zone) => !zone.name.trim());

    if (blank) {
      setSelectedKey(blank.key);
      setError("Cada recinto necesita un nombre.");
      return;
    }

    setIsSaving(true);
    setError(null);

    try {
      await dataSource.replaceSheetZones(
        sheet.id,
        zones.map(({ id, name, floorPlan }) => ({ ...(id ? { id } : {}), name: name.trim(), floorPlan })),
      );
      onDone();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "No se pudieron guardar los recintos.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <div className="grid min-h-0 flex-1 gap-4 2xl:grid-cols-[minmax(0,1fr)_20rem]">
      <SheetCanvas sheet={sheet} visibleLayerIds={visibleLayerIds} zoom={zoom}>
        <div
          ref={surfaceRef}
          role="application"
          aria-label="Arrastra sobre la lámina para dibujar un recinto"
          className="absolute inset-0 cursor-crosshair touch-none"
          onPointerDown={handlePointerDown}
          onPointerMove={handlePointerMove}
          onPointerUp={handlePointerUp}
          onPointerCancel={handlePointerUp}
        >
          {zones.map((zone) => (
            <button
              key={zone.key}
              type="button"
              aria-pressed={zone.key === selectedKey}
              onClick={() => setSelectedKey(zone.key)}
              className="absolute flex items-start rounded-md p-1 text-left"
              style={{
                left: `${zone.floorPlan.left}%`,
                top: `${zone.floorPlan.top}%`,
                width: `${zone.floorPlan.width}%`,
                height: `${zone.floorPlan.height}%`,
                border: `${zone.key === selectedKey ? 3 : 2}px solid ${EDIT_COLOR}`,
                backgroundColor: `${EDIT_COLOR}${zone.key === selectedKey ? "33" : "14"}`,
              }}
            >
              <span className="max-w-full truncate rounded-md bg-blue-600 px-1.5 py-0.5 text-xs font-semibold text-white">
                {zone.name || "Sin nombre"}
              </span>
            </button>
          ))}
          {dragRect && (
            <div
              className="pointer-events-none absolute rounded-md border-2 border-dashed border-blue-600 bg-blue-600/10"
              style={{ left: `${dragRect.left}%`, top: `${dragRect.top}%`, width: `${dragRect.width}%`, height: `${dragRect.height}%` }}
            />
          )}
        </div>
      </SheetCanvas>

      <aside className="flex min-h-0 flex-col gap-3 rounded-2xl border border-line/10 bg-surface p-4">
        <div className="flex flex-col gap-1">
          <h3 className="text-base font-semibold text-content-strong">Recintos de la lámina</h3>
          <p className="text-sm text-content-muted">
            Arrastra sobre la lámina para dibujar un recinto. Se repite en cada piso que cubre la lámina.
          </p>
        </div>

        {pendingProposals.length > 0 && (
          <Button
            variant="secondary"
            size="sm"
            disabled={isSaving}
            onClick={() => setZones((current) => [...current, ...pendingProposals.map(toDraft)])}
          >
            <Sparkles className="h-4 w-4" aria-hidden />
            {`Usar recintos propuestos (${pendingProposals.length})`}
          </Button>
        )}

        <ul className="flex min-h-0 flex-1 flex-col gap-2 overflow-y-auto">
          {zones.length === 0 && (
            <li className="rounded-xl border border-dashed border-line/20 p-4 text-sm text-content-muted">
              Aún no hay recintos.
            </li>
          )}
          {zones.map((zone) => (
            <li
              key={zone.key}
              className={cn(
                "flex items-center gap-2 rounded-xl border p-2",
                zone.key === selectedKey ? "border-blue-600 bg-blue-50" : "border-line/10",
              )}
            >
              <input
                aria-label="Nombre del recinto"
                value={zone.name}
                maxLength={100}
                disabled={isSaving}
                onFocus={() => setSelectedKey(zone.key)}
                onChange={(event) => renameZone(zone.key, event.target.value)}
                className={cn(INPUT_CLASS, "h-9")}
              />
              <Button
                variant="ghost"
                size="icon"
                aria-label={`Quitar ${zone.name || "recinto"}`}
                disabled={isSaving}
                onClick={() => removeZone(zone.key)}
              >
                <Trash2 className="h-4 w-4" aria-hidden />
              </Button>
            </li>
          ))}
        </ul>

        {error && <p role="alert" className="text-sm font-semibold text-red-700">{error}</p>}

        <div className="flex justify-end gap-2">
          <Button variant="secondary" size="sm" onClick={onDone} disabled={isSaving}>Cancelar</Button>
          <Button size="sm" onClick={handleSave} disabled={isSaving}>
            {isSaving && <Loader2 className="h-4 w-4 animate-spin" aria-hidden />}
            Guardar recintos
          </Button>
        </div>
      </aside>
    </div>
  );
}
