import { describe, expect, it } from "vitest";

import { formatWeight } from "./format-weight";

describe("formatWeight", () => {
  it("muestra los puntos base como porcentaje con dos decimales", () => {
    expect(formatWeight(1200)).toBe("12,00 %");
  });

  it("conserva las fracciones de un porcentaje", () => {
    expect(formatWeight(1234)).toBe("12,34 %");
  });
});
