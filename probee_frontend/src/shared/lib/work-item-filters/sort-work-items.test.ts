import type { WorkItem } from "@/types";

import { sortWorkItems } from "./sort-work-items";

const WORK_ITEMS: WorkItem[] = [
  { id: "P02", zoneId: "z", name: "Beta", weightBp: 500, plannedDate: "2026-12-16", criteria: [] },
  { id: "P01", zoneId: "z", name: "Alfa", weightBp: 1200, plannedDate: "2026-12-10", criteria: [] },
  { id: "P03", zoneId: "z", name: "Ñandú", weightBp: 500, plannedDate: "2026-12-16", criteria: [] },
];

function ids(items: WorkItem[]): string[] {
  return items.map((item) => item.id);
}

describe("sortWorkItems", () => {
  it("sorts by planned date and breaks ties by identifier", () => {
    expect(ids(sortWorkItems(WORK_ITEMS, { field: "planned", direction: "asc" }))).toEqual(["P01", "P02", "P03"]);
  });

  it("sorts by weight descending", () => {
    expect(ids(sortWorkItems(WORK_ITEMS, { field: "weight", direction: "desc" }))[0]).toBe("P01");
  });

  it("sorts by name using Spanish collation", () => {
    expect(ids(sortWorkItems(WORK_ITEMS, { field: "name", direction: "asc" }))).toEqual(["P01", "P02", "P03"]);
  });

  it("does not mutate the input", () => {
    const original = ids(WORK_ITEMS);

    sortWorkItems(WORK_ITEMS, { field: "name", direction: "desc" });

    expect(ids(WORK_ITEMS)).toEqual(original);
  });
});
