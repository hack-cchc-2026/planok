export const WALL_HEIGHT = 56;
export const PLAN_CENTER = { x: 500, y: 347 } as const;
export const SCENE_SCALE = 0.1;

export interface WallSegment {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  thickness: number;
}

const OUTER = 9;
const WING = 5;
const PARTITION = 5;
const MIDDLE = 4;

export const WALL_SEGMENTS: readonly WallSegment[] = [
  { x1: 600, y1: 664, x2: 940, y2: 664, thickness: OUTER },
  { x1: 940, y1: 664, x2: 940, y2: 30, thickness: OUTER },
  { x1: 940, y1: 30, x2: 60, y2: 30, thickness: OUTER },
  { x1: 60, y1: 30, x2: 60, y2: 570, thickness: OUTER },
  { x1: 60, y1: 614, x2: 60, y2: 664, thickness: OUTER },
  { x1: 60, y1: 664, x2: 400, y2: 664, thickness: OUTER },
  { x1: 200, y1: 30, x2: 200, y2: 202, thickness: WING },
  { x1: 200, y1: 202, x2: 800, y2: 202, thickness: WING },
  { x1: 800, y1: 202, x2: 800, y2: 30, thickness: WING },
  { x1: 60, y1: 522, x2: 940, y2: 522, thickness: MIDDLE },
  { x1: 350, y1: 522, x2: 350, y2: 664, thickness: PARTITION },
  { x1: 650, y1: 522, x2: 650, y2: 560, thickness: PARTITION },
  { x1: 650, y1: 600, x2: 650, y2: 664, thickness: PARTITION },
];

export interface WallBox {
  position: [number, number, number];
  size: [number, number, number];
}

export function toWorldPosition(planX: number, planY: number): [number, number] {
  return [planX - PLAN_CENTER.x, planY - PLAN_CENTER.y];
}

export function segmentToBox(segment: WallSegment, height = WALL_HEIGHT): WallBox {
  const isHorizontal = segment.y1 === segment.y2;
  const length = Math.abs(isHorizontal ? segment.x2 - segment.x1 : segment.y2 - segment.y1);
  const [worldX, worldZ] = toWorldPosition(
    (segment.x1 + segment.x2) / 2,
    (segment.y1 + segment.y2) / 2,
  );

  const size: [number, number, number] = isHorizontal
    ? [length + segment.thickness, height, segment.thickness]
    : [segment.thickness, height, length + segment.thickness];

  return { position: [worldX, height / 2, worldZ], size };
}
