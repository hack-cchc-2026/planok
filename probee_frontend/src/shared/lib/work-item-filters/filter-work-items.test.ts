import type { WorkItem } from "@/types";

import { filterWorkItems } from "./filter-work-items";

const WORK_ITEMS: WorkItem[] = [
  { id: "P04", zoneId: "z-stalls", name: "Luminarias de platea", weightBp: 700, plannedDate: "2026-12-16", criteria: [] },
  { id: "P05", zoneId: "z-stalls", name: "Alfombra o piso", weightBp: 900, plannedDate: "2026-12-14", criteria: [] },
  { id: "P11", zoneId: "z-stage", name: "Tomacorrientes", weightBp: 400, plannedDate: "2026-12-17", criteria: [] },
];

const STATUSES = { P04: "atrasada", P05: "cumplida", P11: "atrasada" } as const;

describe("filterWorkItems", () => {
  const noFilters = { query: "", zoneId: null, status: null };

  it("returns everything without filters", () => {
    expect(filterWorkItems(WORK_ITEMS, STATUSES, noFilters)).toHaveLength(3);
  });

  it("searches by name ignoring accents and case", () => {
    const result = filterWorkItems(WORK_ITEMS, STATUSES, { ...noFilters, query: "LUMINARIAS" });

    expect(result.map((item) => item.id)).toEqual(["P04"]);
  });

  it("searches by identifier", () => {
    const result = filterWorkItems(WORK_ITEMS, STATUSES, { ...noFilters, query: "p11" });

    expect(result.map((item) => item.id)).toEqual(["P11"]);
  });

  it("filters by zone and status together", () => {
    const result = filterWorkItems(WORK_ITEMS, STATUSES, {
      ...noFilters,
      zoneId: "z-stalls",
      status: "atrasada",
    });

    expect(result.map((item) => item.id)).toEqual(["P04"]);
  });

  it("treats a missing status as pending", () => {
    const result = filterWorkItems(WORK_ITEMS, {}, { ...noFilters, status: "pendiente" });

    expect(result).toHaveLength(3);
  });
});
