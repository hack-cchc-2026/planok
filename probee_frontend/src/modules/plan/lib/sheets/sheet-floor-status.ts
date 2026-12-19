import type { WorkItem, WorkItemStatus, Zone } from "@/types";

import { calculateZoneTone } from "../calculate-zone-tone";
import type { ZoneTone } from "../zone-tone";

export interface ZoneFloorSummary {
  tone: ZoneTone;
  itemCount: number;
  completedCount: number;
}

/**
 * Partidas de la lámina en un piso. La Gantt suele traer partidas de todo un piso ("Tabiquería piso 2"):
 * esas entran sin recinto. Las de un recinto de la lámina entran si son de ese piso o no tienen piso
 * (se ven en todos los pisos que cubre la lámina). Las de recintos de otras láminas, no.
 */
export function listFloorWorkItems(
  workItems: readonly WorkItem[],
  zones: readonly Zone[],
  level: number | null,
): WorkItem[] {
  const zoneIds = new Set(zones.map((zone) => zone.id));

  return workItems.filter((workItem) => {
    if (!workItem.zoneId)
      return level !== null && workItem.level === level;

    if (!zoneIds.has(workItem.zoneId))
      return false;

    return workItem.level === null || workItem.level === undefined || level === null || workItem.level === level;
  });
}

/** Color y conteo de cada recinto según los estados de sus partidas del piso. */
export function summarizeZonesOnFloor(
  zones: readonly Zone[],
  floorWorkItems: readonly WorkItem[],
  statuses: Readonly<Record<string, WorkItemStatus>>,
): Record<string, ZoneFloorSummary> {
  const summaries: Record<string, ZoneFloorSummary> = {};

  for (const zone of zones) {
    const zoneStatuses = floorWorkItems
      .filter((workItem) => workItem.zoneId === zone.id)
      .map((workItem) => statuses[workItem.id] ?? "pendiente");

    summaries[zone.id] = {
      tone: calculateZoneTone(zoneStatuses),
      itemCount: zoneStatuses.length,
      completedCount: zoneStatuses.filter((status) => status === "cumplida").length,
    };
  }

  return summaries;
}

/** Piso con el que se abre una lámina: el primero que tenga partidas, o el primero que cubre. */
export function pickInitialLevel(levels: readonly number[], workItems: readonly WorkItem[], zones: readonly Zone[]): number | null {
  const zoneIds = new Set(zones.map((zone) => zone.id));
  const levelsWithWork = new Set(
    workItems
      .filter((workItem) => !workItem.zoneId || zoneIds.has(workItem.zoneId))
      .map((workItem) => workItem.level),
  );

  return levels.find((level) => levelsWithWork.has(level)) ?? levels[0] ?? null;
}
