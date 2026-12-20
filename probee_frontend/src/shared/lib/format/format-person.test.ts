import { describe, expect, it } from "vitest";

import { formatPerson } from "./format-person";

describe("formatPerson", () => {
  it("adds the company after the name", () => {
    expect(formatPerson("Carlos Soto", "Constructora Andes")).toBe("Carlos Soto (Constructora Andes)");
  });

  it("shows only the name when the company is unknown", () => {
    expect(formatPerson("Carlos Soto", null)).toBe("Carlos Soto");
    expect(formatPerson("Carlos Soto")).toBe("Carlos Soto");
  });
});
