import { filterLateWorkItems } from "./filter-late-work-items";

const LATE_WORK_ITEMS = [
  { workItemId: "P04", zoneId: "z-stalls", name: "Luminarias", plannedDate: "2026-12-16", daysLate: 2 },
  { workItemId: "P11", zoneId: "z-stage", name: "Tomacorrientes", plannedDate: "2026-12-17", daysLate: 1 },
];

describe("filterLateWorkItems", () => {
  it("returns every item without a zone", () => {
    expect(filterLateWorkItems(LATE_WORK_ITEMS, null)).toHaveLength(2);
  });

  it("keeps only the items of the selected zone", () => {
    const filtered = filterLateWorkItems(LATE_WORK_ITEMS, "z-stage");

    expect(filtered.map((item) => item.workItemId)).toEqual(["P11"]);
  });
});
