import type { CurvePoint } from "@/types";

import { MIN_TICK_GAP_PERCENT } from "./report-constants";

export interface CurveTick {
  position: number;
  day: string;
  align: "start" | "center" | "end";
}

export interface CurveGeometry {
  plannedPath: string;
  actualPath: string;
  todayPosition: number | null;
  ticks: CurveTick[];
}

const MILLISECONDS_PER_DAY = 86_400_000;
const FULL_SCALE = 100;

function toDayNumber(day: string): number {
  return Date.parse(`${day}T00:00:00Z`) / MILLISECONDS_PER_DAY;
}

function buildPath(points: Array<{ x: number; y: number }>): string {
  return points
    .map((point, index) => `${index === 0 ? "M" : "L"}${point.x.toFixed(2)} ${point.y.toFixed(2)}`)
    .join(" ");
}

function toPosition(day: string, firstDay: number, span: number): number {
  return span === 0 ? 0 : ((toDayNumber(day) - firstDay) / span) * FULL_SCALE;
}

export function buildCurveGeometry(curve: CurvePoint[], today: string): CurveGeometry {
  const firstPoint = curve[0];
  const lastPoint = curve[curve.length - 1];

  if (!firstPoint || !lastPoint)
    return { plannedPath: "", actualPath: "", todayPosition: null, ticks: [] };

  const firstDay = toDayNumber(firstPoint.day);
  const lastDay = toDayNumber(lastPoint.day);
  const span = lastDay - firstDay;
  const toY = (percent: number) => FULL_SCALE - percent;

  const planned = curve.map((point) => ({
    x: toPosition(point.day, firstDay, span),
    y: toY(point.planned),
  }));
  const actual = curve
    .filter((point) => point.day <= today)
    .map((point) => ({ x: toPosition(point.day, firstDay, span), y: toY(point.actual) }));

  const todayDay = toDayNumber(today);
  const isTodayInRange = todayDay >= firstDay && todayDay <= lastDay;
  const todayPosition = isTodayInRange ? ((todayDay - firstDay) / (span || 1)) * FULL_SCALE : null;

  const ticks: CurveTick[] = [{ position: 0, day: firstPoint.day, align: "start" }];
  if (todayPosition !== null && todayPosition > MIN_TICK_GAP_PERCENT && todayPosition < FULL_SCALE - MIN_TICK_GAP_PERCENT)
    ticks.push({ position: todayPosition, day: today, align: "center" });
  if (span > 0)
    ticks.push({ position: FULL_SCALE, day: lastPoint.day, align: "end" });

  return {
    plannedPath: buildPath(planned),
    actualPath: buildPath(actual),
    todayPosition,
    ticks,
  };
}
