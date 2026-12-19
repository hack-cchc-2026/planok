import { resolvePageTitle } from "./resolve-page-title";

describe("resolvePageTitle", () => {
  it("returns the label of the matching navigation item", () => {
    expect(resolvePageTitle("/dashboard")).toBe("Panel");
  });

  it("falls back to the product name", () => {
    expect(resolvePageTitle("/unknown")).toBe("Probee");
  });
});
