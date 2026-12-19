import type { FloorPlan } from "@/types";

export interface PercentPoint {
  x: number;
  y: number;
}

/** Un recinto más chico que esto (en % de la lámina) se toma como un clic, no como un dibujo. */
export const MIN_ZONE_SIDE_PCT = 1;

function clampPercent(value: number): number {
  return Math.min(100, Math.max(0, value));
}

/** Punto del puntero en % de la caja de la lámina. */
export function toPercentPoint(clientX: number, clientY: number, box: Pick<DOMRect, "left" | "top" | "width" | "height">): PercentPoint {
  return {
    x: clampPercent(((clientX - box.left) / box.width) * 100),
    y: clampPercent(((clientY - box.top) / box.height) * 100),
  };
}

/** Rectángulo entre dos esquinas arrastradas; null si es tan chico que fue un clic. */
export function rectFromCorners(start: PercentPoint, end: PercentPoint): FloorPlan | null {
  const left = Math.min(start.x, end.x);
  const top = Math.min(start.y, end.y);
  const width = Math.abs(end.x - start.x);
  const height = Math.abs(end.y - start.y);

  if (width < MIN_ZONE_SIDE_PCT || height < MIN_ZONE_SIDE_PCT)
    return null;

  return { left: round(left), top: round(top), width: round(width), height: round(height) };
}

function round(value: number): number {
  return Math.round(value * 1000) / 1000;
}

/** Nombre libre para un recinto nuevo: "Recinto 1", "Recinto 2"... */
export function nextZoneName(names: readonly string[]): string {
  const used = new Set(names);
  let index = 1;

  while (used.has(`Recinto ${index}`))
    index += 1;

  return `Recinto ${index}`;
}
