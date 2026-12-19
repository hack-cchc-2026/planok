import { describe, expect, it } from "vitest";

import type { WorkItem, Zone } from "@/types";

import {
  describeLevels,
  formatLevelsInput,
  listFloorWorkItems,
  nextZoneName,
  parseLevels,
  pickInitialLevel,
  rectFromCorners,
  summarizeZonesOnFloor,
  toPercentPoint,
} from ".";

const RECT = { left: 0, top: 0, width: 10, height: 10 };
const ZONES: Zone[] = [
  { id: "R-1", name: "DEPTO X01", floorPlan: RECT, sheetId: "L-1" },
  { id: "R-2", name: "DEPTO X02", floorPlan: RECT, sheetId: "L-1" },
];

function workItem(id: string, zoneId: string | null, level: number | null): WorkItem {
  return { id, zoneId, level, name: id, weightBp: 100, plannedDate: "2027-01-01", criteria: [] };
}

describe("parseLevels", () => {
  it("reads ranges, single floors and basements", () => {
    expect(parseLevels("2-4")).toEqual({ levels: [2, 3, 4], error: null });
    expect(parseLevels("2 al 4, 1")).toEqual({ levels: [1, 2, 3, 4], error: null });
    expect(parseLevels("-2, -1")).toEqual({ levels: [-2, -1], error: null });
    expect(parseLevels("-2 a -1")).toEqual({ levels: [-2, -1], error: null });
    expect(parseLevels("")).toEqual({ levels: [], error: null });
  });

  it("explains what it cannot read", () => {
    expect(parseLevels("pisos dos").error).toBe("No se entiende «pisos dos». Escribe pisos como 2-14 o -2, -1.");
    expect(parseLevels("1-500").error).toBe("Los pisos van del -20 al 200.");
  });
});

describe("describeLevels", () => {
  it("joins consecutive floors", () => {
    expect(describeLevels([4, 2, 3, 14])).toBe("Pisos 2 al 4, Piso 14");
    expect(describeLevels([-2, -1])).toBe("Subterráneos 2 y 1");
    expect(describeLevels([1])).toBe("Piso 1");
    expect(describeLevels([])).toBe("Sin pisos");
    expect(formatLevelsInput([-2, -1, 2, 3, 4])).toBe("-2 al -1, 2 al 4");
  });
});

describe("floor status", () => {
  const workItems = [
    workItem("P1", "R-1", 2),
    workItem("P2", "R-1", 3),
    workItem("P3", "R-2", null),
    workItem("P4", null, 2),
    workItem("P5", "R-9", 2),
  ];

  it("lists the floor work items: whole-floor ones and the zone ones, with zone ones without floor on every floor", () => {
    expect(listFloorWorkItems(workItems, ZONES, 2).map((item) => item.id)).toEqual(["P1", "P3", "P4"]);
    expect(listFloorWorkItems(workItems, ZONES, 3).map((item) => item.id)).toEqual(["P2", "P3"]);
  });

  it("colours each zone by the statuses of its floor work items", () => {
    const summaries = summarizeZonesOnFloor(ZONES, listFloorWorkItems(workItems, ZONES, 2), { P1: "atrasada", P3: "cumplida" });

    expect(summaries["R-1"]).toEqual({ tone: "red", itemCount: 1, completedCount: 0 });
    expect(summaries["R-2"]).toEqual({ tone: "green", itemCount: 1, completedCount: 1 });
  });

  it("opens on the first floor with work", () => {
    expect(pickInitialLevel([1, 2, 3], [workItem("P1", "R-1", 3)], ZONES)).toBe(3);
    expect(pickInitialLevel([1, 2], [], ZONES)).toBe(1);
    expect(pickInitialLevel([1, 2], [workItem("P9", null, 2)], ZONES)).toBe(2);
    expect(pickInitialLevel([], [], ZONES)).toBeNull();
  });
});

describe("drawing zones", () => {
  it("turns two corners into a rectangle in percent, ignoring clicks", () => {
    expect(rectFromCorners({ x: 30, y: 40 }, { x: 10, y: 20 })).toEqual({ left: 10, top: 20, width: 20, height: 20 });
    expect(rectFromCorners({ x: 10, y: 10 }, { x: 10.5, y: 30 })).toBeNull();
  });

  it("keeps the pointer inside the sheet", () => {
    expect(toPercentPoint(250, -10, { left: 50, top: 0, width: 100, height: 200 })).toEqual({ x: 100, y: 0 });
  });

  it("names new zones without repeating", () => {
    expect(nextZoneName(["Recinto 1", "DEPTO X01"])).toBe("Recinto 2");
  });
});
