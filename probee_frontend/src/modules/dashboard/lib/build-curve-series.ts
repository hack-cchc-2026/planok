import type { CurvePoint } from "@/types";

export interface CurveSeriesPoint {
  day: string;
  planned: number;
  actual: number | null;
}

export function buildCurveSeries(curve: CurvePoint[], today: string): CurveSeriesPoint[] {
  return curve.map((point) => ({
    day: point.day,
    planned: point.planned,
    actual: point.day <= today ? point.actual : null,
  }));
}
