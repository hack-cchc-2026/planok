import { describe, expect, it } from "vitest";

import { countWorkItemStatuses } from "./count-work-item-statuses";

describe("countWorkItemStatuses", () => {
  it("counts each status in chart order and drops empty ones", () => {
    const counts = countWorkItemStatuses({
      P01: "pendiente",
      P02: "cumplida",
      P03: "pendiente",
      P04: "atrasada",
    });

    expect(counts).toEqual([
      { status: "cumplida", count: 1 },
      { status: "atrasada", count: 1 },
      { status: "pendiente", count: 2 },
    ]);
  });

  it("returns an empty list without work items", () => {
    expect(countWorkItemStatuses({})).toEqual([]);
  });
});
