import { calculateZoneTone } from "./calculate-zone-tone";

describe("calculateZoneTone", () => {
  it("is red when any work item is late", () => {
    expect(calculateZoneTone(["cumplida", "atrasada", "en_revision"])).toBe("red");
  });

  it("is amber when any work item is observed", () => {
    expect(calculateZoneTone(["cumplida", "observada"])).toBe("amber");
  });

  it("is amber when any work item is in review", () => {
    expect(calculateZoneTone(["pendiente", "en_revision"])).toBe("amber");
  });

  it("is green when nothing is wrong and at least one is completed", () => {
    expect(calculateZoneTone(["cumplida", "pendiente"])).toBe("green");
  });

  it("is green when every work item is completed", () => {
    expect(calculateZoneTone(["cumplida", "cumplida"])).toBe("green");
  });

  it("is gray when no work item has evidence or is overdue", () => {
    expect(calculateZoneTone(["pendiente", "pendiente"])).toBe("gray");
  });

  it("is gray without work items", () => {
    expect(calculateZoneTone([])).toBe("gray");
  });
});
