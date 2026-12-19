import type { CurvePoint } from "@/types";

export interface ChartSize {
  width: number;
  height: number;
  paddingLeft: number;
  paddingRight: number;
  paddingTop: number;
  paddingBottom: number;
}

export interface CurveChart {
  plannedPath: string;
  actualPath: string;
  firstDay: string;
  lastDay: string;
  todayX: number | null;
}

const MAX_PROGRESS = 100;
const MILLISECONDS_PER_DAY = 86_400_000;

function toTimestamp(isoDate: string): number {
  return new Date(`${isoDate}T00:00:00Z`).getTime();
}

function buildPath(points: Array<{ x: number; y: number }>): string {
  return points
    .map((point, index) => `${index === 0 ? "M" : "L"}${point.x.toFixed(1)},${point.y.toFixed(1)}`)
    .join(" ");
}

export function buildCurveChart(
  curve: CurvePoint[],
  today: string,
  size: ChartSize,
): CurveChart | null {
  const firstPoint = curve[0];
  const lastPoint = curve[curve.length - 1];

  if (!firstPoint || !lastPoint)
    return null;

  const startTime = toTimestamp(firstPoint.day);
  const totalDays = Math.max((toTimestamp(lastPoint.day) - startTime) / MILLISECONDS_PER_DAY, 1);
  const plotWidth = size.width - size.paddingLeft - size.paddingRight;
  const plotHeight = size.height - size.paddingTop - size.paddingBottom;

  function toX(day: string): number {
    const elapsedDays = (toTimestamp(day) - startTime) / MILLISECONDS_PER_DAY;

    return size.paddingLeft + (elapsedDays / totalDays) * plotWidth;
  }

  function toY(progress: number): number {
    return size.paddingTop + plotHeight - (progress / MAX_PROGRESS) * plotHeight;
  }

  const plannedPoints = curve.map((point) => ({ x: toX(point.day), y: toY(point.planned) }));
  const actualPoints = curve
    .filter((point) => point.day <= today)
    .map((point) => ({ x: toX(point.day), y: toY(point.actual) }));

  const isTodayInRange = today >= firstPoint.day && today <= lastPoint.day;

  return {
    plannedPath: buildPath(plannedPoints),
    actualPath: buildPath(actualPoints),
    firstDay: firstPoint.day,
    lastDay: lastPoint.day,
    todayX: isTodayInRange ? toX(today) : null,
  };
}
