export const PLAN_VIEW_BOX = { width: 1000, height: 712 } as const;

export const BUILDING_BOUNDS = {
  left: 60,
  top: 30,
  right: 940,
  bottom: 664,
} as const;

export interface RelativePoint {
  x: number;
  y: number;
}

export const WORK_ITEM_MARKER_POSITIONS: Record<string, RelativePoint> = {
  P01: { x: 0.42, y: 0.7 },
  P02: { x: 0.84, y: 0.55 },
  P03: { x: 0.5, y: 0.5 },
  P04: { x: 0.42, y: 0.1 },
  P05: { x: 0.84, y: 0.8 },
  P06: { x: 0.9, y: 0.2 },
  P07: { x: 0.5, y: 0.17 },
  P08: { x: 0.1, y: 0.55 },
  P09: { x: 0.92, y: 0.55 },
  P10: { x: 0.5, y: 0.5 },
  P11: { x: 0.3, y: 0.84 },
  P12: { x: 0.45, y: 0.55 },
  P13: { x: 0.1, y: 0.55 },
  P14: { x: 0.42, y: 0.86 },
  P15: { x: 0.84, y: 0.5 },
};

export const FALLBACK_MARKER_POSITION: RelativePoint = { x: 0.5, y: 0.5 };
