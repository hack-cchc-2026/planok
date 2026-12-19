import { describe, expect, it } from "vitest";

import { describeWorkItemStatus } from "./work-item-status";

describe("describeWorkItemStatus", () => {
  it("returns only the status label when there are no notes", () => {
    expect(describeWorkItemStatus("atrasada")).toBe("Atrasada");
  });

  it("adds each secondary note after the status", () => {
    expect(describeWorkItemStatus("atrasada", ["en_revision"])).toBe("Atrasada · en revisión");
    expect(describeWorkItemStatus("atrasada", ["observada", "en_revision"])).toBe(
      "Atrasada · observada · en revisión",
    );
  });
});
