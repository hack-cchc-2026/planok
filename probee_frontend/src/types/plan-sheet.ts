/** Láminas del plano: una planta (PDF, imagen o DXF) que cubre uno o más pisos, con capas y recintos. */

import type { FloorPlan, Zone } from "./domain";

export type LayerDiscipline = "electrica" | "sanitaria" | "estructura" | "otra";

/** Recinto que el servidor leyó del DXF; la persona lo revisa antes de guardarlo. */
export interface ProposedZone {
  name: string;
  floorPlan: FloorPlan;
}

export interface SheetLayer {
  id: string;
  name: string;
  discipline: LayerDiscipline;
  imageUrl: string;
  width: number;
  height: number;
}

export interface PlanSheet {
  id: string;
  name: string;
  code: string | null;
  /** Pisos que cubre la lámina; una planta tipo cubre varios. */
  levels: number[];
  imageUrl: string;
  width: number;
  height: number;
  sourceFileId: string | null;
  sourcePage: number | null;
  layers: SheetLayer[];
  zones: Zone[];
  proposedZones: ProposedZone[];
}

export interface SheetDraft {
  file: File;
  name: string;
  code: string;
  levels: number[];
  /** Página del PDF, desde 1. */
  page: number | null;
}

export interface LayerDraft {
  sheetId: string;
  file: File;
  name: string;
  discipline: LayerDiscipline;
  page: number | null;
}

export interface SheetChanges {
  name?: string;
  code?: string | null;
  levels?: number[];
}

/** Un recinto por guardar: con id si ya existía. */
export interface SheetZoneInput {
  id?: string;
  name: string;
  floorPlan: FloorPlan;
}
