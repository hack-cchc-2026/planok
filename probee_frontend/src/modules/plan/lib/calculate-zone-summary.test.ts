import type { WorkItem } from "@/types";

import { calculateZoneSummary } from "./calculate-zone-summary";

function buildWorkItem(id: string, weightPct: number): WorkItem {
  return { id, zoneId: "z", name: id, weightPct, plannedDate: "2026-12-10", criteria: [] };
}

describe("calculateZoneSummary", () => {
  it("sums weights and counts items by status", () => {
    const summary = calculateZoneSummary(
      [buildWorkItem("A", 10), buildWorkItem("B", 30), buildWorkItem("C", 10)],
      { A: "cumplida", B: "atrasada", C: "pendiente" },
    );

    expect(summary.totalWeight).toBe(50);
    expect(summary.completedWeight).toBe(10);
    expect(summary.completionPct).toBe(20);
    expect(summary.counts).toEqual({
      cumplida: 1,
      observada: 0,
      en_revision: 0,
      atrasada: 1,
      pendiente: 1,
    });
  });

  it("treats a missing status as pending", () => {
    const summary = calculateZoneSummary([buildWorkItem("A", 10)], {});

    expect(summary.counts.pendiente).toBe(1);
  });

  it("returns zero percent for a zone without items", () => {
    expect(calculateZoneSummary([], {}).completionPct).toBe(0);
  });
});
