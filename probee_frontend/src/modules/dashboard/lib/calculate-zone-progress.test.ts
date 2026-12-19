import type { WorkItem, Zone } from "@/types";

import { calculateZoneProgress } from "./calculate-zone-progress";

const ZONE: Zone = { id: "z", name: "Platea", floorPlan: { left: 0, top: 0, width: 1, height: 1 } };

function buildWorkItem(id: string, weightPct: number, plannedDate: string): WorkItem {
  return { id, zoneId: "z", name: id, weightPct, plannedDate, criteria: [] };
}

describe("calculateZoneProgress", () => {
  it("computes planned and actual percentages against the zone total", () => {
    const [progress] = calculateZoneProgress(
      [ZONE],
      [buildWorkItem("A", 20, "2026-12-10"), buildWorkItem("B", 20, "2026-12-17"), buildWorkItem("C", 60, "2026-12-25")],
      { A: "cumplida", B: "atrasada", C: "pendiente" },
      "2026-12-18",
    );

    expect(progress).toEqual({
      zoneId: "z",
      name: "Platea",
      plannedPct: 40,
      actualPct: 20,
      lateCount: 1,
    });
  });

  it("returns zero for a zone without work items", () => {
    const [progress] = calculateZoneProgress([ZONE], [], {}, "2026-12-18");

    expect(progress?.plannedPct).toBe(0);
    expect(progress?.actualPct).toBe(0);
  });
});
